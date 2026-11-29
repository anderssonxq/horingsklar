"""Pinned b12110 CPU server, loopback-only non-retrying HTTP and owned cleanup."""
import http.client
import json
import math
import os
import secrets
import socket
import threading
import time
import zipfile
import ctypes
import platform
import shutil
from pathlib import Path

from .admission import require
from .common import Failure, MAX_ARTIFACT_BYTES, canonical, no_duplicates, read_json, sha
from .model_attempt import validate_tokens
from .model_dev import SETTINGS, hash_asset
from .owned_process import OwnedProcess
from .v2_io import write_artifact


def decode(raw):
    try:
        return json.loads(raw.decode('utf-8'),object_pairs_hook=no_duplicates,
            parse_constant=lambda _: (_ for _ in ()).throw(Failure('invalid_runtime_json_number')))
    except (ValueError,UnicodeError,RecursionError) as exc:
        raise Failure('invalid_runtime_json') from exc


def verify_assets(root):
    pins=read_json(root/'reviews/d6f933e/RUNTIME_PINS.json')
    model=root/'model-assets/task001'/pins['model']['file']
    archive=root/'runtime-assets/task001'/pins['runtime']['asset']
    for path,pin in [(model,pins['model']),(archive,pins['runtime'])]:
        require(hash_asset(path)==pin['sha256'],'pinned_asset_mismatch')
    extracted=root/'runtime-assets/task001/extracted';members=[]
    require(not extracted.is_symlink(),'runtime_extraction_symlink')
    with zipfile.ZipFile(archive) as z:
        for item in z.infolist():
            if item.is_dir():continue
            path=extracted/item.filename
            require(path.resolve().is_relative_to(extracted.resolve()),'unsafe_runtime_member')
            expected=sha(z.read(item))
            require(hash_asset(path)==expected,'extracted_runtime_mismatch')
            members.append({'path':item.filename,'sha256':expected,'bytes':item.file_size})
    require({p.relative_to(extracted).as_posix() for p in extracted.rglob('*') if p.is_file()}
            =={m['path'] for m in members},'unexpected_runtime_member')
    for path,phrase in [(root/'model-assets/task001/LICENSE','Apache License'),(root/'runtime-assets/task001/LICENSE','MIT License')]:
        require(phrase in path.read_text(encoding='utf-8'),'runtime_licence_missing')
    return model,extracted/'llama-server.exe',{'pins':pins,'extracted_members':members,
        'licence_hashes':{str(p.relative_to(root)):hash_asset(p) for p in
            (root/'model-assets/task001/LICENSE',root/'runtime-assets/task001/LICENSE')},
        'server_sha256':hash_asset(extracted/'llama-server.exe')}


def host_info(root):
    """Read-only native memory observation; no CIM permission changes."""
    info={'os':platform.platform(),'cpu':platform.processor(),'machine':platform.machine(),
        'logical_cpu_count':os.cpu_count(),'free_disk_bytes':shutil.disk_usage(root).free,
        'ram_bytes':None,'ram_source':'unavailable'}
    if os.name=='nt':
        class Memory(ctypes.Structure):
            _fields_=[('length',ctypes.c_ulong),('load',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in
                ('total_physical','available_physical','total_page','available_page','total_virtual','available_virtual','extended_virtual')]
        state=Memory();state.length=ctypes.sizeof(state)
        k=ctypes.WinDLL('kernel32',use_last_error=True)
        k.GlobalMemoryStatusEx.argtypes=[ctypes.POINTER(Memory)]
        if k.GlobalMemoryStatusEx(ctypes.byref(state)):
            info.update(ram_bytes=state.total_physical,available_ram_bytes=state.available_physical,
                        ram_source='GlobalMemoryStatusEx')
    return info


class CancelledConnection(http.client.HTTPConnection):
    """Never reconnect after owner cancellation, including before socket creation."""
    def __init__(self,owner):
        super().__init__('127.0.0.1',owner.port,timeout=610);self.owner=owner

    def connect(self):
        with self.owner.lock:
            require(not self.owner.closed,'runtime_transport_closed')
            sock=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            self.sock=sock  # close() can cancel even before connect() starts.
        sock.connect(('127.0.0.1',self.port))
        with self.owner.lock:require(not self.owner.closed,'runtime_transport_closed')

    def send(self,data):
        with self.owner.lock:require(not self.owner.closed,'runtime_transport_closed')
        return super().send(data)


class Loopback:
    def __init__(self,port,key):
        require(type(port) is int and 0<port<65536,'invalid_loopback_port')
        self.port=port;self.key=key;self.connections=set();self.lock=threading.Lock();self.closed=False

    def request(self,method,path,payload=None,capture=None):
        require((method,path) in {('GET','/health'),('GET','/props'),('GET','/slots'),
            ('POST','/apply-template'),('POST','/tokenize'),('POST','/detokenize'),('POST','/completion')},'unsupported_runtime_endpoint')
        connection=CancelledConnection(self)
        with self.lock:
            require(not self.closed,'runtime_transport_closed');self.connections.add(connection)
        stream=None;status=None;complete=False;transport_error=None
        try:
            if capture:stream=capture.open('xb')
            connection.request(method,path,body=canonical(payload) if payload is not None else None,
                headers={'Content-Type':'application/json','Authorization':'Bearer '+self.key})
            response=connection.getresponse();status=response.status;raw=bytearray()
            while True:
                chunk=response.read1(min(16384,MAX_ARTIFACT_BYTES+1-len(raw)))
                if not chunk:break
                raw.extend(chunk)
                if stream:
                    remaining=max(0,MAX_ARTIFACT_BYTES-stream.tell())
                    stream.write(chunk[:remaining]);stream.flush();os.fsync(stream.fileno())
                require(len(raw)<=MAX_ARTIFACT_BYTES,'runtime_response_byte_limit')
            complete=True
            require(response.status==200,'runtime_http_status_'+str(response.status))
            return bytes(raw)
        except http.client.HTTPException as exc:
            transport_error={'type':type(exc).__name__,'category':'runtime_http_protocol_error'}
            raise Failure('runtime_http_protocol_error') from exc
        except OSError as exc:
            category='runtime_connection_error' if isinstance(exc,(ConnectionError,TimeoutError)) else 'runtime_transport_io_error'
            transport_error={'type':type(exc).__name__,'category':category,'errno':exc.errno}
            raise Failure(category) from exc
        finally:
            if stream:
                retained=stream.tell();stream.close()
                write_artifact(capture.with_suffix('.transport.json'),{'status':status,'response_complete':complete,
                    'retained_bytes':retained,'prefix_only':not complete,'max_bytes':MAX_ARTIFACT_BYTES,
                    'transport_error':transport_error})
            connection.close()
            with self.lock:self.connections.discard(connection)

    def close(self):
        with self.lock:self.closed=True;connections=list(self.connections)
        for connection in connections:
            try:
                if connection.sock:connection.sock.shutdown(socket.SHUT_RDWR)
            except OSError:pass
            connection.close()


class Runtime:
    """One process, one possible completion. prepare never generates tokens."""
    def __init__(self,root,out):
        self.root=root;self.out=out;self.process=None;self.client=None;self.closed=False
        self.worker=None;self.completion_started=False;self.checks={};self.cleanup_error=False
        self.guard=threading.Lock()

    def prepare(self,messages,schema,stop):
        started=time.monotonic();stop.check()
        model,exe,assets=verify_assets(self.root)
        write_artifact(self.out/'assets.json',assets)
        write_artifact(self.out/'host.json',host_info(self.root))
        stop.check()
        with socket.socket() as bound:
            bound.bind(('127.0.0.1',0));port=bound.getsockname()[1]
        self.client=Loopback(port,secrets.token_hex(24))
        argv=[str(exe),'--model',str(model),'--device','none','--gpu-layers','0',
            '--threads','8','--threads-batch','8','--threads-http','1','--parallel','1',
            '--ctx-size','8192','--n-predict','2048','--seed','42','--temp','0.2',
            '--samplers','temperature','--no-warmup','--no-cache-prompt','--cache-ram','0',
            '--no-cache-idle-slots','--cache-reuse','0','--no-context-shift',
            '--no-cont-batching','--host','127.0.0.1','--port',str(port),'--no-webui',
            '--slots','--jinja','--api-key',self.client.key]
        help_text=(self.root/'runtime-assets/task001/verified-help.txt').read_text(encoding='utf-8')
        for arg in argv:
            if arg.startswith('--'):require(arg in help_text,'runtime_flag_not_verified')
        write_artifact(self.out/'launch.json',{'argv':argv[:-1]+['<redacted-ephemeral>'],
            'cwd':str(exe.parent),'binding':'127.0.0.1','port':port,'settings':SETTINGS,
            'environment_policy':'inherited, LLAMA_/GGML_/MTMD_ overrides removed; never logged'})
        env={k:v for k,v in os.environ.items() if not k.upper().startswith(('LLAMA_','GGML_','MTMD_'))}
        stop.check()
        with self.guard:
            require(not self.closed,'runtime_closed_before_launch')
            self.process=OwnedProcess(argv,self.out/'server.stdout.txt',self.out/'server.stderr.txt',env=env)
        while True:
            stop.check()
            require(not self.closed,'runtime_transport_closed')
            require(self.process.poll() is None,'runtime_startup_exit')
            try:
                health=decode(self.client.request('GET','/health'))
                if health.get('status')=='ok':break
            except (OSError,Failure,http.client.HTTPException):
                stop.check()
            require(time.monotonic()-started<120,'runtime_startup_deadline')
            time.sleep(.05)
        props=decode(self.client.request('GET','/props'));slots=decode(self.client.request('GET','/slots'))
        write_artifact(self.out/'properties.json',props);write_artifact(self.out/'slots.json',slots)
        require(props.get('total_slots')==1 and len(slots)==1 and slots[0].get('n_ctx')==8192
                and slots[0].get('is_processing') is False,'runtime_slot_context')
        require(Path(props['model_path']).resolve()==model.resolve(),'runtime_loaded_model')
        require('12110' in props['build_info'] or 'cd959bae9' in props['build_info'],'runtime_build_mismatch')
        require(isinstance(props.get('chat_template'),str) and props['chat_template'],'runtime_chat_template_missing')
        write_artifact(self.out/'chat-template.json',{'template':props['chat_template'],'source':'loaded_model_props'})
        rendered=decode(self.client.request('POST','/apply-template',{'messages':messages,'add_generation_prompt':True}))
        full=rendered.get('prompt');require(isinstance(full,str),'runtime_template_response')
        write_artifact(self.out/'formatted-prompt.json',rendered)
        require(full.startswith('<|im_start|>system\n') and full.endswith('<|im_start|>assistant\n'),
                'runtime_assistant_prefix_or_control_tokens')
        token_config={'content':full,'add_special':True,'parse_special':True,'with_pieces':True}
        tokenized=decode(self.client.request('POST','/tokenize',token_config))
        write_artifact(self.out/'tokenization.json',{'request':token_config,'response':tokenized,
            'model_sha256':assets['pins']['model']['sha256']})
        rows=tokenized.get('tokens');require(isinstance(rows,list),'runtime_tokenization_response')
        tokens=[r['id'] for r in rows]
        # Retain actual count even when it exceeds budget; never shorten the input.
        write_artifact(self.out/'prompt-tokens.json',{'tokens':tokens,'actual_count':len(tokens)})
        require(any(r.get('piece')=='<|im_start|>' for r in rows),'runtime_special_tokens_not_parsed')
        roundtrip=decode(self.client.request('POST','/detokenize',{'tokens':tokens}))
        write_artifact(self.out/'detokenized.json',roundtrip)
        require(roundtrip.get('content')==full,'runtime_token_roundtrip')
        validate_tokens(tokens)
        defaults=props['default_generation_settings']
        params=defaults.get('params',defaults)
        require(params.get('seed')==42 and math.isclose(params.get('temperature',0),.2,abs_tol=1e-6)
                and params.get('samplers')==['temperature'],'runtime_sampling_defaults')
        request={'prompt':tokens,'n_predict':2048,'n_cmpl':1,'seed':42,'temperature':.2,
            'samplers':['temperature'],'dynatemp_range':0.,'dynatemp_exponent':1.,
            'top_k':40,'top_p':.95,'min_p':.05,'typical_p':1.,'repeat_penalty':1.,
            'repeat_last_n':0,'presence_penalty':0.,'frequency_penalty':0.,'dry_multiplier':0.,
            'xtc_probability':0.,'mirostat':0,'ignore_eos':False,'stop':[],
            'stream':False,'cache_prompt':False,'n_cache_reuse':0,'n_keep':0,'id_slot':0,
            'return_tokens':True,'n_probs':0,'t_max_predict_ms':0,'json_schema':schema}
        write_artifact(self.out/'completion-request.json',request)
        self.request=request
        self.checks={'actual_prompt_tokens':len(tokens),'startup_seconds':time.monotonic()-started,
            'context':8192,'generation_limit':2048,'schema_constrained':True,
            'template_roundtrip':True,'assistant_prefix_verified':True,'special_tokens_parsed':True,
            'resolved_default_settings':defaults,'requested_sampling':{k:v for k,v in request.items() if k not in ('prompt','json_schema')},
            'expected_effective_settings':{**params,**{k:v for k,v in request.items() if k not in ('prompt','json_schema')}},
            'runtime_pid':self.process.pid}
        write_artifact(self.out/'runtime-ready.json',self.checks)
        return tokens

    def complete_once(self):
        require(not self.completion_started,'runtime_completion_already_started')
        self.completion_started=True
        return self.client.request('POST','/completion',self.request,self.out/'raw-response.bin')

    def close(self):
        with self.guard:
            if self.closed:
                require(not self.cleanup_error,'owned_process_cleanup_failed')
                return
            self.closed=True
        if self.client:self.client.close()
        if self.process:self.process.close()
        if self.client:
            for name in ('server.stdout.txt','server.stderr.txt'):
                path=self.out/name
                if path.exists():
                    raw=path.read_bytes();redacted=raw.replace(self.client.key.encode(),b'<redacted-ephemeral>')
                    if redacted!=raw:path.write_bytes(redacted)
        write_artifact(self.out/'cleanup.json',{'owned_pid':self.process.pid if self.process else None,
            'job_closed':True,'owned_parent_termination_verified':self.process.cleanup_verified if self.process else True,
            'transport_closed':self.client.closed if self.client else True})
        self.cleanup_error=bool(self.process and not self.process.cleanup_verified)
        require(not self.cleanup_error,'owned_process_cleanup_failed')
