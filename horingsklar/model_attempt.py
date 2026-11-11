"""Exclusive attempt journal and mock-testable controller. No live backend.

A real runtime backend is deliberately unavailable until pinned runtime inspection.
The only callable driver below accepts an explicitly MOCK_TEST backend. Tests must
use a temporary journal; they cannot reserve or reset the real Task001 budget.
"""
import os
import queue
import threading
import time
import uuid
from pathlib import Path

from .admission import require
from .common import Failure, StopControl, canonical, read_json, sha, MAX_ARTIFACT_BYTES
from .model_dev import SETTINGS


class AttemptJournal:
    """Existing, malformed, reserved or unknown records all prohibit reservation.

    No reset/retry method exists. Writes are fsynced; transitions replace atomically.
    send_intent is durable BEFORE calling a transport and conservatively consumes
    the budget even if that call's delivery is uncertain.
    """
    def __init__(self, path):
        self.path=Path(path)
        self.owner=None

    def reserve(self, binding, kind):
        require(kind in ('MOCK_TEST','LOCAL_MODEL_DEVELOPMENT'),'attempt_kind')
        self.path.parent.mkdir(parents=True,exist_ok=True)
        owner=uuid.uuid4().hex
        record={'schema_version':1,'kind':kind,'owner':owner,'state':'reserved',
                'binding':binding,'requests_reserved':1,'requests_sent':0,
                'requests_completed':0,'verdict':None}
        try:
            with self.path.open('xb') as stream:
                stream.write(canonical(record));stream.flush();os.fsync(stream.fileno())
        except FileExistsError as exc:
            raise Failure('attempt_budget_already_recorded') from exc
        self.owner=owner
        return record

    def transition(self, state, **fields):
        record=read_json(self.path)
        require(self.owner is not None and record['owner']==self.owner,'attempt_owner_mismatch')
        allowed={'reserved':('send_intent','stopped_before_send'),
                 'send_intent':('completed','unknown')}
        require(state in allowed.get(record['state'],()),'attempt_transition')
        record.update(fields,state=state)
        temporary=self.path.with_name(self.path.name+'.'+uuid.uuid4().hex+'.tmp')
        with temporary.open('xb') as stream:
            stream.write(canonical(record));stream.flush();os.fsync(stream.fileno())
        os.replace(temporary,self.path)
        return record


def waiting(call, seconds, stop, clock=time.monotonic):
    """External wall-clock/stop polling; caller must close its owned backend."""
    stop.check()
    output=queue.Queue(maxsize=1)
    def work():
        try:
            stop.check()
            output.put((True,call()))
        except Exception as exc:output.put((False,exc))
    thread=threading.Thread(target=work,daemon=True);thread.start()
    started=clock()
    while True:
        stop.check()
        if clock()-started>=seconds:
            raise Failure('runtime_deadline_exceeded')
        try:ok,value=output.get(timeout=0.02)
        except queue.Empty:continue
        stop.check()
        if clock()-started>=seconds:
            raise Failure('runtime_deadline_exceeded')
        if not ok:raise value
        return value


def validate_tokens(tokens):
    require(isinstance(tokens,list) and all(type(t) is int and t>=0 for t in tokens), 'invalid_token_ids')
    require(0<len(tokens)<=SETTINGS['prompt_limit'] and
            len(tokens)+SETTINGS['generation_limit']<=SETTINGS['context'],'prompt_token_budget')


def validate_response(response, tokens):
    require(isinstance(response,dict) and set(response)=={
        'raw','prompt_tokens','generation_tokens','generated_token_ids','stop_reason','truncated'},'runtime_response_fields')
    require(type(response['prompt_tokens']) is int and response['prompt_tokens']==len(tokens),'prompt_accounting_mismatch')
    count=response['generation_tokens']
    require(type(count) is int and 0<=count<=SETTINGS['generation_limit'],'generation_token_budget')
    require(response['stop_reason']=='eos' and response['truncated'] is False,'generation_incomplete')
    ids=response['generated_token_ids']
    require(ids is None or isinstance(ids,list) and len(ids)==count and all(type(t) is int and t>=0 for t in ids),'generation_accounting_mismatch')
    raw=response['raw']
    require(isinstance(raw,bytes) and raw.isascii() and len(raw)<=MAX_ARTIFACT_BYTES,'model_payload_bound_or_ascii')


def mock_attempt(backend, journal, binding, messages, schema, stop=None,
                 clock=time.monotonic, limits=SETTINGS):
    """Exercise lifecycle with a test double; NEVER a real generation entry point.

    backend.prepare must return fully templated tokens and close must cancel its
    owned work. Exact real-template/tokenizer verification is still a prerequisite
    for implementing any live backend. Test usage counters are not model calls.
    """
    require(getattr(backend,'kind',None)=='MOCK_TEST','live_backend_not_implemented')
    stop=stop or StopControl();reserved=False;sent=False;response=None
    started=clock()
    try:
        stop.check()
        tokens=waiting(lambda:backend.prepare(messages,schema,dict(SETTINGS)),limits['startup_seconds'],stop,clock)
        validate_tokens(tokens);stop.check()
        journal.reserve(binding,'MOCK_TEST');reserved=True
        stop.check()
        journal.transition('send_intent',requests_sent=0, mock_requests_sent=None,
                           mock_send_intent=True)
        sent=True
        generation_start=clock()
        response=waiting(lambda:backend.complete(list(tokens),schema,dict(SETTINGS)),limits['generation_seconds'],stop,clock)
        validate_response(response,tokens)
        record=journal.transition('completed',requests_completed=0,mock_requests_completed=1,mock_requests_sent=1,
                    verdict='response_received_not_yet_validated',prompt_tokens=response['prompt_tokens'],
                    generation_tokens=response['generation_tokens'],stop_reason=response['stop_reason'],
                    truncated=response['truncated'],response_sha256=sha(response['raw']),
                    startup_seconds=generation_start-started,generation_seconds=clock()-generation_start)
        return response,record
    except Exception:
        if reserved:
            journal.transition('unknown' if sent else 'stopped_before_send',verdict='unsuccessful_mock')
        raise
    finally:
        backend.close()
