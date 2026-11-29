"""Small test-owned setup/device controls; no real assets are damaged."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from horingsklar.common import Failure,PROJECT_ROOT
from horingsklar.product_runtime import LocalModel,select_vulkan_device
from scripts.download_prototype import download,prepare_assets


class SetupProduct(unittest.TestCase):
    def test_any_enumerated_vulkan_model_and_explicit_unique_choice(self):
        text='Available devices:\n  Vulkan0: Intel Arc (8000 MiB)\n  Vulkan1: NVIDIA Example (12000 MiB)\n'
        self.assertEqual(select_vulkan_device(text),'Vulkan0')
        self.assertEqual(select_vulkan_device(text,'Vulkan1'),'Vulkan1')
        self.assertEqual(select_vulkan_device(text,'nvidia'),'Vulkan1')
        for choice in ('Vulkan9','MiB'):
            with self.assertRaises(Failure):select_vulkan_device(text,choice)
        with self.assertRaises(Failure):select_vulkan_device('No devices')

    def test_explicit_backend_failure_does_not_silently_switch_cpu(self):
        class Stop:
            def check(self):pass
            def cancelled(self):return False
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'config').mkdir();(root/'config/prototype-model.json').write_bytes((PROJECT_ROOT/'config/prototype-model.json').read_bytes())
            model=LocalModel(root,backend='vulkan');calls=[]
            def start(mode,stop):calls.append(mode);raise Failure('vulkan_device_not_available')
            with patch.object(model,'_start',start):
                with self.assertRaises(Failure):model.start(Stop(),lambda _:None)
            self.assertEqual(calls,['vulkan']);self.assertFalse(model.status()['loaded']);model.close()

    def test_cache_hash_reuse_idempotence_and_corruption_rejection(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);cache=root/'cache';cache.write_bytes(b'original test bytes');target=root/'target'
            expected=hashlib.sha256(cache.read_bytes()).hexdigest()
            download('https://invalid.example',target,expected,len(cache.read_bytes()),cached=cache,offline=True)
            download('https://invalid.example',target,expected,cached=cache,offline=True)
            self.assertEqual(target.read_bytes(),cache.read_bytes())
            target.write_bytes(b'wrong')
            with self.assertRaisesRegex(RuntimeError,'preserved'):download('',target,expected,cached=cache,offline=True)
            self.assertEqual(target.read_bytes(),b'wrong');self.assertEqual(cache.read_bytes(),b'original test bytes')

    def test_missing_offline_assets_fail_without_a_success_marker(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'config').mkdir()
            (root/'config/prototype-model.json').write_bytes((PROJECT_ROOT/'config/prototype-model.json').read_bytes())
            with self.assertRaisesRegex(RuntimeError,'Offline asset missing'):prepare_assets(root,offline=True)
            self.assertFalse((root/'model-assets/prototype/Qwen3-8B-Q4_K_M.gguf').exists())

    def test_interrupted_cache_copy_recovers_without_partial_final_or_unrelated_changes(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);cache=root/'cache';cache.write_bytes(b'small original asset');target=root/'asset'
            unrelated=root/'.asset.cache-copy-unrelated.part';unrelated.write_bytes(b'preserve me')
            expected=hashlib.sha256(cache.read_bytes()).hexdigest();original_open=Path.open
            class Interrupted:
                def __init__(self,stream):self.stream=stream;self.reads=0
                def __enter__(self):return self
                def __exit__(self,*args):self.stream.close()
                def read(self,n):
                    self.reads+=1
                    if self.reads>1:raise KeyboardInterrupt('test-owned interrupted copy')
                    return self.stream.read(4)
            def opened(path,*args,**kwargs):
                stream=original_open(path,*args,**kwargs)
                return Interrupted(stream) if path==cache and args==('rb',) else stream
            # Cache validation completes before the interrupted source stream opens.
            from scripts import download_prototype as downloader
            with patch.object(downloader,'digest',return_value=expected),patch.object(Path,'open',opened):
                with self.assertRaises(KeyboardInterrupt):download('',target,expected,cached=cache,offline=True)
            self.assertFalse(target.exists());self.assertEqual(list(root.glob('.*.part')),[unrelated])
            download('',target,expected,len(cache.read_bytes()),cached=cache,offline=True)
            self.assertEqual(target.read_bytes(),cache.read_bytes());self.assertEqual(unrelated.read_bytes(),b'preserve me')

    def test_copied_stage_mismatch_never_promotes_and_existing_destination_is_not_overwritten(self):
        from scripts import download_prototype as downloader
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);cache=root/'cache';cache.write_bytes(b'complete original');target=root/'asset'
            expected=hashlib.sha256(cache.read_bytes()).hexdigest();real_digest=downloader.digest
            def mismatched(path):return '0'*64 if path.name.startswith('.asset.cache-copy-') else real_digest(path)
            with patch.object(downloader,'digest',side_effect=mismatched):
                with self.assertRaisesRegex(RuntimeError,'Copied cache size/hash mismatch'):download('',target,expected,cached=cache,offline=True)
            self.assertFalse(target.exists());self.assertEqual(cache.read_bytes(),b'complete original')
            self.assertEqual(list(root.glob('.*.part')),[])
            target.write_bytes(b'unrelated existing destination')
            with self.assertRaisesRegex(RuntimeError,'preserved'):download('',target,expected,cached=cache,offline=True)
            self.assertEqual(target.read_bytes(),b'unrelated existing destination')
            with self.assertRaisesRegex(RuntimeError,'Cache hash mismatch'):download('',root/'other','0'*64,cached=cache,offline=True)
            self.assertFalse((root/'other').exists())

    def test_cmd_entry_is_checkout_relative_and_has_no_personal_runtime(self):
        cmd=(PROJECT_ROOT/'start-horingsklar.cmd').read_text()
        self.assertIn('%~dp0',cmd);self.assertNotIn('D:',cmd);self.assertNotIn('Users',cmd)
        bootstrap=(PROJECT_ROOT/'scripts/start-product.ps1').read_text()
        self.assertIn('HORINGSKLAR_PYTHON',bootstrap);self.assertIn('No accessible CPython',bootstrap)
