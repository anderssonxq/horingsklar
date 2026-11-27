"""Persistent, pinned local Qwen3 server. One active notice; no chat history."""
import atexit
import json
import math
import os
import re
from pathlib import Path
import secrets
import socket
import subprocess
import threading
import time
import uuid
import zipfile

from .admission import require
from .common import PROJECT_ROOT,Failure,canonical,read_json,sha,MAX_ARTIFACT_BYTES
from .model_dev import hash_asset
from .owned_process import OwnedProcess
from .qwen_runtime import Loopback,decode,host_info
from .v2_io import write_artifact


def wait_for(call,seconds,stop,cancel):
    """Bounded wall clock independent of runtime settings. No automatic retries."""
    import queue
    result=queue.Queue(maxsize=1)
    def worker():
        try:stop.check();result.put((True,call()))
        except BaseException as exc:result.put((False,exc))
    stop.check();thread=threading.Thread(target=worker,daemon=True);start=time.monotonic();thread.start()
    try:
        while True:
            stop.check()
            require(time.monotonic()-start<seconds,'request_timeout')
            try:ok,value=result.get(timeout=.05)
            except queue.Empty:continue
            stop.check()
            require(time.monotonic()-start<seconds,'request_timeout')
            if not ok:raise value
            return value
    except BaseException:
        cleanup=None
        try:cancel()
        except (Failure,OSError) as exc:cleanup=exc
        thread.join(5)
        require(not thread.is_alive(),'runtime_worker_cleanup_failed')
        if cleanup:raise Failure('runtime_cleanup_failed') from cleanup
        raise


def select_vulkan_device(text,requested=None):
    """Use only backend-enumerated IDs; never guess a vendor/model-specific ID."""
    devices=re.findall(r'^\s*(Vulkan\d+):\s*([^\r\n]+)',text,re.M)
    require(bool(devices),'vulkan_device_not_available')
    if requested:
        matches=[row for row in devices if row[0]==requested or requested.casefold() in row[1].casefold()]
        require(len(matches)==1,'vulkan_device_choice_not_unique_or_missing')
        return matches[0][0]
    return devices[0][0]


class LocalModel:
    def __init__(self,root=PROJECT_ROOT,backend=None,device=None):
        self.root=root;self.pins=read_json(root/'config/prototype-model.json')
        self.backend=backend or os.environ.get('HORINGSKLAR_BACKEND','auto')
        self.requested_device=device or os.environ.get('HORINGSKLAR_DEVICE')
        require(self.backend in ('auto','vulkan','cpu'),'invalid_backend_choice')
        require(not self.requested_device or self.backend!='cpu','device_not_used_in_cpu_mode')
        self.process=None;self.client=None;self.properties=None;self.info={};self._verified_model=None
        self._guard=threading.Lock();self._closed=False;self._starting=False;atexit.register(self.close)

    @property
    def name(self):return self.pins['model']['repository']+' · Q4_K_M'

    def status(self):
        with self._guard:
            alive=self.process is not None and self.process.poll() is None
            loaded=alive and self.properties is not None and not self._closed
            return {'loaded':loaded,'state':'loaded' if loaded else 'loading' if self._starting else 'not_loaded',
                'requested_backend':self.backend,'backend':self.info.get('mode') if loaded else None,'device':self.info.get('device') if loaded else None}

    def assets(self,mode):
        model=self.root/'model-assets/prototype'/self.pins['model']['file']
        require(model.is_file(),'model_assets_missing')
        signature=(model.stat().st_size,model.stat().st_mtime_ns)
        if self._verified_model!=signature:
            require(signature[0]==self.pins['model']['bytes'] and hash_asset(model)==self.pins['model']['sha256'],'model_hash_mismatch')
            self._verified_model=signature
        licence=self.root/'model-assets/prototype/LICENSE'
        require(licence.is_file() and 'Apache License' in licence.read_text(encoding='utf-8'),'model_licence_missing')
        runtime=self.pins['runtime'];key='vulkan' if mode=='vulkan' else 'cpu'
        archive=self.root/'runtime-assets/prototype'/runtime[key+'_file']
        if not archive.exists() and key=='cpu':archive=self.root/'runtime-assets/task001'/runtime['cpu_file']
        require(archive.is_file(),'runtime_assets_missing')
        require(hash_asset(archive)==runtime[key+'_sha256'],'runtime_hash_mismatch')
        extracted=self.root/'runtime-assets/prototype'/('extracted-'+key)
        extracted.mkdir(parents=True,exist_ok=True);seen=set();members=[]
        with zipfile.ZipFile(archive) as z:
            require(z.testzip() is None,'runtime_archive_crc')
            for member in z.infolist():
                target=extracted/member.filename
                require('\\' not in member.filename and ':' not in member.filename and target.resolve().is_relative_to(extracted.resolve()),'unsafe_runtime_archive')
                require(member.filename.casefold() not in seen,'duplicate_runtime_member');seen.add(member.filename.casefold())
                if member.is_dir():continue
                require(member.file_size<=200_000_000 and (member.external_attr>>16)&0o170000!=0o120000,'unsafe_runtime_archive')
                raw=z.read(member)
                if target.exists():require(not target.is_symlink() and target.read_bytes()==raw,'runtime_extraction_changed')
                else:
                    target.parent.mkdir(parents=True,exist_ok=True)
                    with target.open('xb') as stream:stream.write(raw)
                members.append({'name':member.filename,'sha256':sha(raw)})
        require({p.relative_to(extracted).as_posix() for p in extracted.rglob('*') if p.is_file()}
                =={m['name'] for m in members},'unexpected_runtime_member')
        exe=extracted/'llama-server.exe'
        return model,exe,{'mode':mode,'model':self.pins['model'],'runtime':runtime,
            'executable_sha256':hash_asset(exe),'runtime_members':members,'host':host_info(self.root)}

    def start(self,stop,progress):
        if self.process and self.process.poll() is None:return
        self._starting=True
        try:self._start_preferred(stop,progress)
        finally:self._starting=False

    def _start_preferred(self,stop,progress):
        self.close();self._closed=False
        preferred=self.backend if self.backend!='auto' else 'vulkan' if (self.root/'runtime-assets/prototype'/self.pins['runtime']['vulkan_file']).exists() else 'cpu'
        failures=[]
        for mode in ([preferred,'cpu'] if preferred=='vulkan' and self.backend=='auto' and not self.requested_device else [preferred]):
            stop.check()
            try:
                progress('Kontrollerer modell og laster '+('Vulkan' if mode=='vulkan' else 'CPU')+' …')
                wait_for(lambda:self._start(mode,stop),120,stop,self.close)
                self.info['startup_fallbacks']=failures
                return
            except Failure as exc:
                self.close()
                if str(exc) in ('stop_requested','request_timeout') and stop.cancelled():raise
                failures.append({'mode':mode,'code':str(exc)})
                if mode=='cpu' or self.backend!='auto' or self.requested_device:raise
                self._closed=False
                progress('Vulkan kunne ikke startes. Starter samme modell på CPU …')

    def _start(self,mode,stop):
        model,exe,info=self.assets(mode)
        logs=self.root/'runs/product-runtime'/uuid.uuid4().hex;logs.mkdir(parents=True)
        env={k:v for k,v in os.environ.items() if not k.upper().startswith(('LLAMA_','GGML_','MTMD_'))}
        flags={'cwd':exe.parent,'env':env,'capture_output':True,'timeout':15}
        if os.name=='nt':flags['creationflags']=subprocess.CREATE_NO_WINDOW
        version=subprocess.run([str(exe),'--version'],**flags)
        help_result=subprocess.run([str(exe),'--help'],**flags)
        version_text=(version.stdout+version.stderr).decode('utf-8',errors='replace')
        help_text=help_result.stdout.decode('utf-8',errors='replace')
        require(version.returncode==0 and 'build 12110, commit cd959bae9' in version_text,'runtime_version_mismatch')
        write_artifact(logs/'version.json',{'text':version_text,'executable_sha256':info['executable_sha256']})
        device='none'
        if mode=='vulkan':
            devices=subprocess.run([str(exe),'--list-devices'],**flags)
            text=(devices.stdout+devices.stderr).decode('utf-8',errors='replace')
            write_artifact(logs/'devices.json',{'exit':devices.returncode,'text':text})
            require(devices.returncode==0,'vulkan_device_not_available')
            device=select_vulkan_device(text,self.requested_device)
            info['devices']=text
        with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
        key=secrets.token_hex(24);client=Loopback(port,key)
        argv=[str(exe),'--model',str(model),'--device',device,'--gpu-layers','99' if mode=='vulkan' else '0',
            '--threads','8','--threads-batch','8','--threads-http','1','--parallel','1','--ctx-size','8192',
            '--no-warmup','--log-verbosity','4','--no-cache-prompt','--cache-ram','0','--no-cache-idle-slots','--cache-reuse','0',
            '--no-context-shift','--no-cont-batching','--host','127.0.0.1','--port',str(port),'--no-webui',
            '--slots','--jinja','--chat-template-kwargs','{"enable_thinking":false}',
            '--reasoning-budget','0','--api-key',key]
        require(all(x in help_text for x in argv if x.startswith('--')),'runtime_flag_unavailable')
        write_artifact(logs/'launch.json',{'argv':argv[:-1]+['<redacted>'],'info':info})
        with self._guard:
            require(not self._closed,'runtime_cancelled_before_launch')
            self.client=client;self.process=OwnedProcess(argv,logs/'stdout.txt',logs/'stderr.txt',env)
        start=time.monotonic()
        while True:
            stop.check();require(not self._closed,'runtime_cancelled')
            require(self.process.poll() is None,'runtime_startup_failed')
            try:
                if decode(client.request('GET','/health')).get('status')=='ok':break
            except Failure:pass
            require(time.monotonic()-start<115,'runtime_startup_timeout');time.sleep(.1)
        properties=decode(client.request('GET','/props'))
        require(properties.get('total_slots')==1 and properties['default_generation_settings']['n_ctx']==8192,'runtime_context_mismatch')
        require(properties['model_path']==str(model) and properties['build_info']=='b12110-cd959bae9','loaded_model_mismatch')
        require('enable_thinking' in properties.get('chat_template',''),'model_chat_template_unsupported')
        self.properties=properties;self.info=info|{'model_name':self.name,'device':device,'version':version_text,'logs':str(logs)}

    def prepare(self,messages,schema,stop,out):
        stop.check();client=self.client
        props=self.properties;slots=decode(client.request('GET','/slots'))
        require(isinstance(slots,list) and len(slots)==1 and slots[0]['id']==0 and slots[0]['n_ctx']==8192
                and slots[0]['is_processing'] is False,'runtime_slot_not_ready')
        body={'messages':messages,'chat_template_kwargs':{'enable_thinking':False},'enable_thinking':False}
        formatted=decode(client.request('POST','/apply-template',body));full=formatted['prompt']
        require(isinstance(full,str) and full.endswith('<think>\n\n</think>\n\n'),'thinking_control_not_applied')
        tokenized=decode(client.request('POST','/tokenize',{'content':full,'add_special':True,'parse_special':True,'with_pieces':False}))
        tokens=tokenized['tokens']
        require(isinstance(tokens,list) and all(type(t) is int and t>=0 for t in tokens),'tokenizer_response_invalid')
        require(0<len(tokens)<=6144 and len(tokens)+2048<=8192,'notice_exceeds_model_context')
        roundtrip=decode(client.request('POST','/detokenize',{'tokens':tokens}))
        require(roundtrip['content']==full,'tokenizer_roundtrip_failed')
        request={'prompt':tokens,'n_predict':2048,'n_cmpl':1,'id_slot':0,'seed':42,'temperature':.2,
            'samplers':['temperature'],'stream':False,'cache_prompt':False,'n_cache_reuse':0,
            'return_tokens':True,'ignore_eos':False,'stop':[],'json_schema':schema,'n_keep':0}
        for name,value in [('properties.json',props),('slots.json',slots),('formatted-prompt.json',formatted),
            ('prompt-tokens.json',tokenized),('request.json',request),('runtime.json',self.info)]:write_artifact(out/name,value)
        return request

    def complete(self,request,out):
        # Exactly ONE HTTP completion, no retry. Raw response is saved by Loopback
        # before any parsing/acceptance check can discard it.
        return decode(self.client.request('POST','/completion',request,out/'raw-response.bin'))

    def close(self):
        with self._guard:
            self._closed=True;client=self.client;process=self.process;self.client=None;self.process=None
            self.properties=None
        if client:client.close()
        if process:
            process.close()
            require(process.cleanup_verified,'runtime_cleanup_failed')


def validate_response(response,request,props,slots):
    """Versioned product b12110 native accounting; context comes from actual slot."""
    try:
        require(isinstance(response,dict),'runtime_response_shape')
        require(len(canonical(response))<=MAX_ARTIFACT_BYTES,'runtime_response_size')
        require(isinstance(request['prompt'],list) and 0<len(request['prompt'])<=6144
                and all(type(t) is int and t>=0 for t in request['prompt']),'prompt_accounting_mismatch')
        require(type(request['id_slot']) is int and request['id_slot']==0
                and type(request['n_predict']) is int and request['n_predict']==2048
                and type(request['seed']) is int and request['seed']==42
                and type(request['temperature']) in (int,float) and request['temperature']==.2
                and request['samplers']==['temperature'] and request['cache_prompt'] is False,'request_settings_mismatch')
        require(type(props['total_slots']) is int and props['total_slots']==1
                and type(props['default_generation_settings']['n_ctx']) is int
                and isinstance(slots,list) and len(slots)==1
                and type(slots[0]['id']) is int and slots[0]['is_processing'] is False,'context_evidence_mismatch')
        n=len(request['prompt']);generated=response['tokens_predicted'];timing=response['timings']
        require(type(generated) is int and 0<generated<=2048 and n+generated<=8192,'generation_token_budget')
        for value in (response['tokens_evaluated'],timing['prompt_n']):
            require(type(value) is int and value==n,'prompt_accounting_mismatch')
        require(type(timing['cache_n']) is int and timing['cache_n']==0,'unexpected_actual_prompt_reuse')
        require(type(timing['predicted_n']) is int and timing['predicted_n']==generated,'generation_accounting_mismatch')
        require(isinstance(response['tokens'],list) and len(response['tokens'])==generated
                and all(type(t) is int and t>=0 for t in response['tokens']),'generation_accounting_mismatch')
        require(type(response['tokens_cached']) is int and response['tokens_cached']==n+generated-1,'slot_history_mismatch')
        require(response['stop'] is True and response['stop_type']=='eos' and response['truncated'] is False,'generation_incomplete')
        require(type(response['id_slot']) is int and response['id_slot']==request['id_slot']==slots[0]['id']==0
                and type(slots[0]['n_ctx']) is int and slots[0]['n_ctx']==props['default_generation_settings']['n_ctx']==8192,'context_evidence_mismatch')
        settings=response['generation_settings']
        require(type(settings['seed']) is int and settings['seed']==42
                and type(settings['n_predict']) is int and settings['n_predict']==2048
                and type(settings['temperature']) in (int,float) and math.isclose(settings['temperature'],.2,abs_tol=1e-6)
                and settings['samplers']==['temperature'],'sampling_mismatch')
        require(isinstance(response['content'],str),'invalid_model_payload')
        return response['content'].encode('utf-8')
    except (KeyError,IndexError,TypeError,ValueError,OverflowError) as exc:raise Failure('runtime_response_shape') from exc
