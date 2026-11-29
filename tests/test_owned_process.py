"""Harmless Windows process-tree checks; never a model invocation."""
import ctypes
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from horingsklar.owned_process import OwnedProcess


@unittest.skipUnless(os.name=='nt','Windows Job Object implementation')
class ProcessOwnership(unittest.TestCase):
    def test_owned_parent_and_child_die_unrelated_process_survives(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            # Both are individually owned jobs; closing one must spare the other.
            survivor=OwnedProcess([sys.executable,'-c','import time;time.sleep(30)'],root/'safe.out',root/'safe.err')
            script=root/'parent.py'
            script.write_text("import subprocess,sys,time\nfrom pathlib import Path\np=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)'])\nPath(sys.argv[1]).write_text(str(p.pid))\ntime.sleep(30)\n",encoding='utf-8')
            owned=None;child_handle=None
            k=ctypes.WinDLL('kernel32',use_last_error=True)
            k.OpenProcess.argtypes=[ctypes.c_ulong,ctypes.c_int,ctypes.c_ulong];k.OpenProcess.restype=ctypes.c_void_p
            k.WaitForSingleObject.argtypes=[ctypes.c_void_p,ctypes.c_ulong]
            k.CloseHandle.argtypes=[ctypes.c_void_p]
            try:
                owned=OwnedProcess([sys.executable,str(script),str(root/'child.pid')],root/'owned.out',root/'owned.err')
                deadline=time.monotonic()+5
                while not (root/'child.pid').exists() and time.monotonic()<deadline:time.sleep(.02)
                self.assertTrue((root/'child.pid').exists())
                child_handle=k.OpenProcess(0x100000,False,int((root/'child.pid').read_text()))
                self.assertTrue(child_handle)
                owned.close()
                self.assertTrue(owned.cleanup_verified)
                self.assertEqual(k.WaitForSingleObject(child_handle,5000),0)
                self.assertIsNone(survivor.poll())
            finally:
                if owned:owned.close()
                if child_handle:k.CloseHandle(child_handle)
                survivor.close()
            self.assertTrue(survivor.cleanup_verified)
