"""Isolated hash-bound synthetic upload harness; never normal production startup.

Only this test server substitutes synthetic provenance for the real-upload review
gate, for one configured original fixture. Body/decode/extraction/question/UI paths
are shared with production. It permits two deliberate question actions, no retries.
"""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from horingsklar.common import PROJECT_ROOT,Failure,sha
from horingsklar.admission import require
from horingsklar.pdf_web import PdfFeature,decode_upload
from horingsklar.pdf_document import review_spec
from horingsklar.product import ProductService
from horingsklar.product_runtime import LocalModel
from horingsklar.product_web import Application,LocalServer,make_handler


class ValidationPdf(PdfFeature):
    def __init__(self,app,fixture):super().__init__(app);self.fixture=fixture;self.questions=set()

    def limits(self):
        return {**super().limits(),'synthetic_validation_fixture':{k:self.fixture[k] for k in ('id','filename','sha256','bytes')}}

    def upload_input(self,body):
        if body.get('synthetic_example') is True:return super().upload_input(body)
        require(body.get('synthetic_validation_fixture')==self.fixture['id'] and body.get('review_confirm') is False,'pdf_review_required')
        raw,filename=decode_upload(body)
        require(filename==self.fixture['filename'] and len(raw)==self.fixture['bytes'] and sha(raw)==self.fixture['sha256'],'pdf_validation_fixture_mismatch')
        review=review_spec({},synthetic=True);review['synthetic_validation_fixture_sha256']=self.fixture['sha256']
        return raw,filename,review

    def begin(self,body,session,upload=False):
        key=(session,body.get('action_id'))
        if not upload:
            require(key in self.questions or len(self.questions)<2,'validation_question_limit')
            self.questions.add(key)
        return super().begin(body,session,upload)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--fixture',type=Path,required=True);p.add_argument('--port',type=int,default=59113)
    a=p.parse_args();require(a.fixture.resolve().is_relative_to((PROJECT_ROOT/'tmp').resolve()),'validation_fixture_path')
    fixture=json.loads(a.fixture.with_suffix('.json').read_bytes())
    require(fixture['generator_id']=='large-pdf-original-1' and fixture['human_review'] is None and fixture['kind']=='original_project_synthetic','validation_fixture_contract')
    require(sha(a.fixture.read_bytes())==fixture['sha256'],'validation_fixture_hash')
    app=Application(ProductService(PROJECT_ROOT,LocalModel(backend='vulkan',device='Vulkan0'),True));app.pdf=ValidationPdf(app,fixture)
    server=LocalServer(('127.0.0.1',a.port),make_handler(app))
    print(f'Isolated original-synthetic PDF validation: http://127.0.0.1:{a.port}; at most TWO deliberate questions.',flush=True)
    try:server.serve_forever(poll_interval=.2)
    except KeyboardInterrupt:pass
    finally:server.server_close();app.service.close()


if __name__=='__main__':main()
