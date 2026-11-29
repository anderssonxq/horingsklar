"""Artificial live-orchestration test doubles; ZERO actual model completions."""
import copy
import json
import http.server
import http.client
import threading
from pathlib import Path
import shutil
import tempfile
import time
import unittest
from unittest.mock import patch

from horingsklar.common import Failure,StopControl,canonical,read_json,sha
from horingsklar.model_dev import load_input
from horingsklar.qwen_live import (LiveJournal,budget_audit,execute,live_messages,
    replay_real,validate_live_response)
from horingsklar.qwen_runtime import Loopback,CancelledConnection
from test_model_dev import artificial_payload

ROOT=Path(__file__).resolve().parents[1]


class ArtificialRuntime:
    """Test-only simulated usage; tokens below are not measurements."""
    def __init__(self,root,out):
        self.root=root;self.out=out;self.closed=False;self.calls=0
        packet,book,clock=load_input(root)
        self.response={'content':canonical(artificial_payload(book)).decode(),
            'tokens_evaluated':3,'tokens_predicted':2,'tokens':[1,2],
            'stop_type':'eos','truncated':False,'tokens_cached':0,
            'timings':{'predicted_n':2},'generation_settings':{'n_ctx':8192,'params':{
                'n_predict':2048,'seed':42,'temperature':.2,'samplers':['temperature']}}}
    def prepare(self,messages,schema,stop):
        (self.out/'prompt-tokens.json').write_bytes(canonical({'tokens':[11,12,13],'actual_count':3}))
        return [11,12,13]
    def complete_once(self):self.calls+=1;return canonical(self.response)
    def close(self):self.closed=True


class LiveOrchestration(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        dest=self.root/'fixtures/v2/alternative.json';dest.parent.mkdir(parents=True)
        shutil.copyfile(ROOT/'fixtures/v2/alternative.json',dest)
        self.backends=[]
    def run_fake(self,generate=True,change=None,limits=None,stop=None):
        def factory(root,out):
            fake=ArtificialRuntime(root,out)
            if change:change(fake)
            self.backends.append(fake);return fake
        opts={'backend_factory':factory,'root':self.root,'stop':stop}
        if limits:opts['limits']=limits
        return execute(self.root/('run-'+str(len(self.backends))),generate,**opts)

    def test_preflight_never_reserves_or_sends(self):
        out,report=self.run_fake(False)
        self.assertEqual(report['status'],'runtime_ready_no_request')
        self.assertEqual(self.backends[0].calls,0)
        self.assertFalse((self.root/'task-state/task001/attempt.json').exists())
        self.assertTrue(self.backends[0].closed)

    def test_simulated_success_and_replay_with_historical_call_accounting(self):
        out,report=self.run_fake()
        self.assertEqual(report['status'],'proposal_accepted')
        self.assertEqual(report['new_requests_sent'],1)
        envelope=read_json(out/'envelope.json')
        self.assertEqual(envelope['result']['model_calls'],1)  # simulated historical call
        self.assertEqual(envelope['method'],'local-qwen-cpu-dev-1')
        self.assertEqual(replay_real(out)['new_model_calls'],0)
        self.assertEqual(self.backends[0].calls,1)
        self.assertTrue(self.backends[0].closed)
        _,second=self.run_fake()
        self.assertEqual(second['failure_code'],'prior_attempt_record_blocks_request')
        self.assertEqual(self.backends[1].calls,0)

    def test_usage_and_raw_retained_before_limit_rejection(self):
        out,report=self.run_fake(change=lambda f:f.response.update(stop_type='limit',tokens_predicted=2048))
        self.assertEqual(report['failure_code'],'generation_incomplete')
        self.assertEqual(read_json(out/'observed-response.json')['tokens_predicted'],2048)
        self.assertTrue((out/'raw-response.bin').exists())
        self.assertEqual(read_json(out/'attempt.json')['state'],'rejected')
        self.assertFalse((out/'card.md').exists());self.assertFalse((out/'envelope.json').exists())

    def test_strict_proposal_failure_retains_raw_payload_and_usage(self):
        def bad(fake):
            payload=json.loads(fake.response['content']);payload['temporal'][0]['id']='invented'
            fake.response['content']=json.dumps(payload)
        out,report=self.run_fake(change=bad)
        self.assertEqual(report['failure_code'],'v2_wrong_temporal_id')
        self.assertIn(b'invented',(out/'model-payload.bin').read_bytes())
        self.assertEqual(read_json(out/'attempt.json')['requests_completed'],1)
        self.assertEqual(read_json(out/'observed-response.json')['stop_type'],'eos')
        self.assertFalse((out/'card.md').exists())

    def test_invalid_runtime_json_remains_available(self):
        def malformed(fake):
            def call():fake.calls+=1;return b'{"content":broken'
            fake.complete_once=call
        out,report=self.run_fake(change=malformed)
        self.assertEqual(report['failure_code'],'invalid_runtime_json')
        self.assertEqual((out/'raw-response.bin').read_bytes(),b'{"content":broken')
        self.assertEqual(report['new_requests_completed'],1)

    def test_timeout_preserves_partial_response_and_unknown_send(self):
        def block(fake):
            def call():
                fake.calls+=1;(fake.out/'raw-response.bin').write_bytes(b'partial')
                while not fake.closed:time.sleep(.005)
                raise OSError('artificial cancellation')
            fake.complete_once=call
        out,report=self.run_fake(change=block,limits={'startup_seconds':1,'generation_seconds':.03})
        self.assertEqual(report['failure_code'],'runtime_deadline_exceeded')
        self.assertEqual((out/'raw-response.bin').read_bytes(),b'partial')
        record=read_json(out/'attempt.json')
        self.assertEqual(record['state'],'unknown');self.assertIsNone(record['requests_sent'])
        self.assertTrue(self.backends[0].closed)
        _,again=self.run_fake();self.assertEqual(again['failure_code'],'prior_attempt_record_blocks_request')

    def test_stop_during_generation_retains_and_cancels(self):
        stopfile=self.root/'STOP';stop=StopControl(stopfile)
        def block(fake):
            def call():
                fake.calls+=1;stopfile.touch()
                while not fake.closed:time.sleep(.005)
                raise OSError('artificial cancellation')
            fake.complete_once=call
        out,report=self.run_fake(change=block,stop=stop)
        self.assertEqual(report['failure_code'],'stop_requested')
        self.assertEqual(self.backends[0].calls,1);self.assertTrue(self.backends[0].closed)
        self.assertEqual(read_json(out/'attempt.json')['state'],'unknown')

    def test_stop_at_send_intent_prevents_transport(self):
        stopfile=self.root/'STOP';original=LiveJournal.update
        def update(journal,state,**fields):
            record=original(journal,state,**fields)
            if state=='send_intent':stopfile.touch()
            return record
        with patch.object(LiveJournal,'update',update):
            out,report=self.run_fake(stop=StopControl(stopfile))
        self.assertEqual(report['failure_code'],'stop_requested')
        self.assertEqual(self.backends[0].calls,0)
        self.assertEqual(read_json(out/'attempt.json')['state'],'unknown')

    def test_startup_timeout_and_token_budget_do_not_reserve(self):
        def timeout(fake):
            def prepare(*args):
                while not fake.closed:time.sleep(.005)
                raise OSError('cancelled startup')
            fake.prepare=prepare
        _,report=self.run_fake(change=timeout,limits={'startup_seconds':.03,'generation_seconds':1})
        self.assertEqual(report['failure_code'],'runtime_deadline_exceeded')
        self.assertFalse((self.root/'task-state/task001/attempt.json').exists())
        def oversized(fake):fake.prepare=lambda *args:[1]*6145
        _,report=self.run_fake(change=oversized)
        self.assertEqual(report['failure_code'],'prompt_token_budget')
        self.assertFalse((self.root/'task-state/task001/attempt.json').exists())

    def test_malformed_or_reserved_journal_prevents_start(self):
        path=self.root/'task-state/task001/attempt.json';path.parent.mkdir(parents=True)
        path.write_bytes(b'broken')
        _,report=self.run_fake()
        self.assertEqual(report['failure_code'],'prior_attempt_record_blocks_request')
        self.assertEqual(path.read_bytes(),b'broken')
        with self.assertRaises(Failure):LiveJournal(path).reserve({},'a','b')

    def test_response_constraints_and_full_sampling_preserved(self):
        f=ArtificialRuntime(self.root,self.root)
        base=f.response
        for key,value in [('truncated',True),('tokens_evaluated',4),('tokens_predicted',2049),
                          ('tokens_cached',1),('stop_type','word'),('content','æ')]:
            with self.subTest(key=key),self.assertRaises(Failure):
                validate_live_response({**base,key:value},[11,12,13])
        invalid=copy.deepcopy(base);invalid['generation_settings']['params']['seed']=43
        with self.assertRaises(Failure):validate_live_response(invalid,[11,12,13])

    def test_saved_output_tampering_and_binding_rejected(self):
        out,report=self.run_fake()
        card=out/'card.md';card.write_bytes(card.read_bytes()+b'tampered')
        with self.assertRaisesRegex(Failure,'digest'):replay_real(out)

    def test_completion_request_is_not_retried_on_transport_failure(self):
        def broken(fake):
            def call():fake.calls+=1;raise OSError('artificial transport failure')
            fake.complete_once=call
        out,report=self.run_fake(change=broken)
        self.assertEqual(report['status'],'unsuccessful_attempt')
        self.assertEqual(self.backends[0].calls,1)
        self.assertEqual(read_json(out/'attempt.json')['state'],'unknown')

    def test_usage_retained_when_stop_arrives_with_completed_transport(self):
        stopfile=self.root/'STOP'
        def completed_then_stop(fake):
            def call():
                fake.calls+=1;raw=canonical(fake.response)
                (fake.out/'raw-response.bin').write_bytes(raw)
                stopfile.touch();return raw
            fake.complete_once=call
        out,report=self.run_fake(change=completed_then_stop,stop=StopControl(stopfile))
        self.assertEqual(report['failure_code'],'stop_requested')
        self.assertEqual(read_json(out/'observed-response.json')['tokens_predicted'],2)
        self.assertEqual(report['actual_generation_tokens'],2)
        self.assertFalse((out/'card.md').exists())

    def test_failed_cleanup_rejects_success_and_still_retains_outcome(self):
        def broken_cleanup(fake):
            def close():fake.closed=True;raise Failure('owned_process_cleanup_failed')
            fake.close=close
        out,report=self.run_fake(change=broken_cleanup)
        self.assertEqual(report['failure_code'],'owned_process_cleanup_failed')
        self.assertEqual(report['status'],'unsuccessful_attempt')
        self.assertEqual(read_json(out/'attempt.json')['state'],'rejected')
        self.assertEqual(read_json(out/'observed-response.json')['tokens_predicted'],2)
        self.assertFalse((out/'envelope.json').exists());self.assertFalse((out/'card.md').exists())
        self.assertTrue((out/'outcome.json').exists())

    def test_artifact_failure_is_separate_and_cannot_allow_retry(self):
        from horingsklar.qwen_live import write_artifact
        def failed(path,*args,**kwargs):
            if path.name=='envelope.json':raise Failure('artificial_persistence_failure')
            return write_artifact(path,*args,**kwargs)
        with patch('horingsklar.qwen_live.write_artifact',failed):out,report=self.run_fake()
        self.assertEqual(report['status'],'unsuccessful_attempt')
        self.assertEqual(report['artifact_failure_code'],'artificial_persistence_failure')
        self.assertEqual(read_json(out/'attempt.json')['requests_completed'],1)
        self.assertFalse((out/'card.md').exists())
        _,again=self.run_fake();self.assertEqual(again['failure_code'],'prior_attempt_record_blocks_request')


class ArtificialHTTP(unittest.TestCase):
    """Python fake HTTP server, never llama-server or an LLM completion."""
    def exercise(self,body,status=200):
        seen=[]
        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self,*args):pass
            def do_POST(self):
                seen.append(self.path)
                self.rfile.read(int(self.headers['Content-Length']))
                self.send_response(status);self.send_header('Content-Length',str(len(body)));self.end_headers()
                try:self.wfile.write(body)
                except (OSError,ConnectionError):pass
        server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
        worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
        self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        client=Loopback(server.server_port,'artificial-test-key');self.addCleanup(client.close)
        return client,seen

    def test_http_failure_is_one_request_with_body_preserved(self):
        client,seen=self.exercise(b'{"error":"artificial"}',400)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'raw-response.bin'
            with self.assertRaisesRegex(Failure,'runtime_http_status_400'):
                client.request('POST','/completion',{'test_only':True},path)
            self.assertEqual(path.read_bytes(),b'{"error":"artificial"}')
            self.assertEqual(read_json(path.with_suffix('.transport.json'))['status'],400)
        self.assertEqual(seen,['/completion'])

    def test_transport_overflow_is_bounded_and_explicit(self):
        client,seen=self.exercise(b'x'*2_000_001)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'raw-response.bin'
            with self.assertRaisesRegex(Failure,'runtime_response_byte_limit'):
                client.request('POST','/completion',{},path)
            self.assertEqual(path.stat().st_size,2_000_000)
            receipt=read_json(path.with_suffix('.transport.json'))
            self.assertTrue(receipt['prefix_only']);self.assertFalse(receipt['response_complete'])
        self.assertEqual(len(seen),1)

    def test_forbidden_path_and_closed_transport_send_nothing(self):
        client,seen=self.exercise(b'{}')
        with self.assertRaises(Failure):client.request('GET','https://example.com/')
        client.close()
        with self.assertRaises(Failure):client.request('POST','/completion',{})
        self.assertEqual(seen,[])

    def test_close_before_socket_creation_cannot_reconnect(self):
        client,seen=self.exercise(b'{}');registered=threading.Event();proceed=threading.Event();errors=[]
        original=CancelledConnection.connect
        def paused(connection):
            registered.set();proceed.wait(2);return original(connection)
        def call():
            try:client.request('POST','/completion',{'artificial':True})
            except Exception as exc:errors.append(exc)
        with patch.object(CancelledConnection,'connect',paused):
            worker=threading.Thread(target=call);worker.start()
            self.assertTrue(registered.wait(2));client.close();proceed.set();worker.join(2)
        self.assertFalse(worker.is_alive());self.assertEqual(seen,[])
        self.assertEqual(len(errors),1);self.assertIsInstance(errors[0],Failure)

    def test_malformed_http_is_fixed_retained_failure(self):
        client,seen=self.exercise(b'{}')
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'raw-response.bin'
            with patch.object(CancelledConnection,'getresponse',side_effect=http.client.BadStatusLine('artificial')):
                with self.assertRaisesRegex(Failure,'runtime_http_protocol_error'):
                    client.request('POST','/completion',{},path)
            receipt=read_json(path.with_suffix('.transport.json'))
            self.assertEqual(receipt['transport_error']['category'],'runtime_http_protocol_error')
            self.assertFalse(receipt['response_complete'])
