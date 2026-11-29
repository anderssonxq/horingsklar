"""Windows child launched suspended into a private kill-on-close Job Object.

No PID enumeration, global process termination, shell or persistent service.
Assignment must succeed before its primary thread is resumed.
"""
import ctypes
from ctypes import wintypes as w
import os
from pathlib import Path
import subprocess
import time

from .common import Failure


class OwnedProcess:
    def __init__(self, argv, stdout, stderr, env=None):
        if os.name!='nt':raise Failure('windows_runtime_required')
        import msvcrt
        k=ctypes.WinDLL('kernel32',use_last_error=True);self.k=k
        class Basic(ctypes.Structure):
            _fields_=[('process_time',ctypes.c_longlong),('job_time',ctypes.c_longlong),
                ('flags',w.DWORD),('min_working',ctypes.c_size_t),('max_working',ctypes.c_size_t),
                ('active_processes',w.DWORD),('affinity',ctypes.c_size_t),
                ('priority',w.DWORD),('scheduling',w.DWORD)]
        class IO(ctypes.Structure):
            _fields_=[(name,ctypes.c_ulonglong) for name in ('read_ops','write_ops','other_ops','read_bytes','write_bytes','other_bytes')]
        class Extended(ctypes.Structure):
            _fields_=[('basic',Basic),('io',IO),('process_memory',ctypes.c_size_t),
                ('job_memory',ctypes.c_size_t),('peak_process',ctypes.c_size_t),('peak_job',ctypes.c_size_t)]
        class Startup(ctypes.Structure):
            _fields_=[('cb',w.DWORD),('reserved',w.LPWSTR),('desktop',w.LPWSTR),('title',w.LPWSTR),
                ('x',w.DWORD),('y',w.DWORD),('xsize',w.DWORD),('ysize',w.DWORD),
                ('xcount',w.DWORD),('ycount',w.DWORD),('fill',w.DWORD),('flags',w.DWORD),
                ('show',w.WORD),('reserved2count',w.WORD),('reserved2',ctypes.POINTER(w.BYTE)),
                ('stdin',w.HANDLE),('stdout',w.HANDLE),('stderr',w.HANDLE)]
        class PI(ctypes.Structure):
            _fields_=[('process',w.HANDLE),('thread',w.HANDLE),('pid',w.DWORD),('tid',w.DWORD)]
        class Accounting(ctypes.Structure):
            _fields_=[(name,ctypes.c_longlong) for name in ('user','kernel','period_user','period_kernel')]+[
                (name,w.DWORD) for name in ('page_faults','total_processes','active_processes','terminated_processes')]
        self.Accounting=Accounting
        k.CreateJobObjectW.argtypes=[ctypes.c_void_p,w.LPCWSTR];k.CreateJobObjectW.restype=w.HANDLE
        k.SetInformationJobObject.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD]
        k.AssignProcessToJobObject.argtypes=[w.HANDLE,w.HANDLE]
        k.TerminateJobObject.argtypes=[w.HANDLE,w.UINT]
        k.QueryInformationJobObject.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD,ctypes.c_void_p]
        k.CreateProcessW.argtypes=[w.LPCWSTR,w.LPWSTR,ctypes.c_void_p,ctypes.c_void_p,w.BOOL,w.DWORD,
                                  ctypes.c_void_p,w.LPCWSTR,ctypes.POINTER(Startup),ctypes.POINTER(PI)]
        k.ResumeThread.argtypes=[w.HANDLE];k.ResumeThread.restype=w.DWORD
        k.CloseHandle.argtypes=[w.HANDLE];k.TerminateProcess.argtypes=[w.HANDLE,w.UINT]
        k.WaitForSingleObject.argtypes=[w.HANDLE,w.DWORD];k.WaitForSingleObject.restype=w.DWORD
        k.GetExitCodeProcess.argtypes=[w.HANDLE,ctypes.POINTER(w.DWORD)]
        self.job=k.CreateJobObjectW(None,None);self.process=None;self.pid=None;self.closed=False;self.cleanup_verified=False
        if not self.job:raise Failure('owned_job_create_failed')
        limits=Extended();limits.basic.flags=0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        if not k.SetInformationJobObject(self.job,9,ctypes.byref(limits),ctypes.sizeof(limits)):
            self.close();raise Failure('owned_job_limits_failed')
        files=[];pi=PI()
        try:
            files=[open(os.devnull,'rb'),open(stdout,'xb'),open(stderr,'xb')]
            handles=[msvcrt.get_osfhandle(f.fileno()) for f in files]
            for handle in handles:os.set_handle_inheritable(handle,True)
            startup=Startup();startup.cb=ctypes.sizeof(startup);startup.flags=0x100
            startup.stdin,startup.stdout,startup.stderr=handles
            cmd=ctypes.create_unicode_buffer(subprocess.list2cmdline([str(x) for x in argv]))
            child_env=env if env is not None else dict(os.environ)
            block=ctypes.create_unicode_buffer('\0'.join(k+'='+v for k,v in sorted(child_env.items(),key=lambda x:x[0].upper()))+'\0\0')
            if not k.CreateProcessW(str(argv[0]),cmd,None,None,True,0x08000404,block,
                                   str(Path(argv[0]).resolve().parent),ctypes.byref(startup),ctypes.byref(pi)):
                raise Failure('owned_process_create_failed')
            self.process=pi.process;self.pid=pi.pid
            if not k.AssignProcessToJobObject(self.job,self.process):
                k.TerminateProcess(self.process,1)
                raise Failure('owned_job_assignment_failed')
            if k.ResumeThread(pi.thread)==0xffffffff:raise Failure('owned_process_resume_failed')
        except BaseException:
            self.close();raise
        finally:
            if pi.thread:k.CloseHandle(pi.thread)
            for f in files:f.close()

    def poll(self):
        if self.process is None:return None
        if self.k.WaitForSingleObject(self.process,0)==0x102:return None
        code=w.DWORD()
        if not self.k.GetExitCodeProcess(self.process,ctypes.byref(code)):raise Failure('owned_process_status_failed')
        return code.value

    def close(self):
        if getattr(self,'closed',False):return
        self.closed=True
        tree_done=True
        if self.job:
            # Waiting for the parent alone misses descendants (including Python's
            # venv launcher child). Keep the job queryable until all members exit.
            tree_done=bool(self.k.TerminateJobObject(self.job,1))
            deadline=time.monotonic()+5
            while tree_done:
                accounting=self.Accounting()
                if not self.k.QueryInformationJobObject(self.job,1,ctypes.byref(accounting),ctypes.sizeof(accounting),None):
                    tree_done=False;break
                if accounting.active_processes==0:break
                if time.monotonic()>=deadline:tree_done=False;break
                time.sleep(.01)
            tree_done=bool(self.k.CloseHandle(self.job)) and tree_done;self.job=None
        if self.process:
            self.cleanup_verified=self.k.WaitForSingleObject(self.process,5000)==0 and tree_done
            self.k.CloseHandle(self.process);self.process=None
        else:self.cleanup_verified=True
