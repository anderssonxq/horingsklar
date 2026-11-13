"""Browser startup/API contract using artificial model only; no real inference."""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import re
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

from horingsklar.product import ProductService
from horingsklar.product_web import Application,make_handler,LocalServer
from test_product import FakeModel


class ProductHTTP(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.model=FakeModel(Path(self.tmp.name));self.app=Application(ProductService(Path(self.tmp.name),model=self.model))
        self.server=LocalServer(('127.0.0.1',0),make_handler(self.app))
        threading.Thread(target=self.server.serve_forever,daemon=True).start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        self.base='http://127.0.0.1:'+str(self.server.server_port)

    def request(self,path,data=None,token=True):
        headers={'Content-Type':'application/json'}
        if token:headers['X-Horingsklar-Token']=self.app.token
        req=urllib.request.Request(self.base+path,data=json.dumps(data).encode() if data is not None else None,headers=headers)
        return urllib.request.urlopen(req)

    def test_startup_analysis_poll_evidence_and_downloads_do_not_generate_twice(self):
        with self.request('/',token=False) as r:page=r.read().decode()
        self.assertIn('Analyser høring',page);self.assertIn(self.app.token,page)
        with self.request('/api/examples') as r:example=json.load(r)[0]
        body={'action_id':'http-click','form':{**example,'kind':'SYNTHETIC','synthetic_confirm':True,'mode':'model'}}
        with self.request('/api/analyse',body) as r:job=json.load(r)
        deadline=time.monotonic()+3
        while job['status']=='running' and time.monotonic()<deadline:
            time.sleep(.02)
            with self.request('/api/jobs/'+job['id']) as r:job=json.load(r)
        self.assertEqual(job['status'],'saved')
        for kind in ('markdown','json'):
            with self.request('/api/jobs/'+job['id']+'/'+kind) as r:self.assertTrue(r.read())
        with self.request('/api/analyse',body) as r:self.assertEqual(json.load(r)['id'],job['id'])
        self.assertEqual(self.model.calls,1)

    def test_no_token_and_cross_origin_requests_are_rejected_without_inference(self):
        with self.assertRaises(urllib.error.HTTPError) as err:self.request('/api/examples',token=False)
        self.assertEqual(err.exception.code,403)
        req=urllib.request.Request(self.base+'/api/analyse',data=b'{}',headers={
            'X-Horingsklar-Token':self.app.token,'Origin':'https://external.example'})
        with self.assertRaises(urllib.error.HTTPError) as err:urllib.request.urlopen(req)
        self.assertEqual(err.exception.code,403);self.assertEqual(self.model.calls,0)

    def test_second_live_instance_cannot_reuse_the_same_port(self):
        with self.assertRaises(OSError):LocalServer(self.server.server_address,make_handler(self.app))
        self.assertEqual(self.model.calls,0)
