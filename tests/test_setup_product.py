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

    def test_cmd_entry_is_checkout_relative_and_has_no_personal_runtime(self):
        cmd=(PROJECT_ROOT/'start-horingsklar.cmd').read_text()
        self.assertIn('%~dp0',cmd);self.assertNotIn('D:',cmd);self.assertNotIn('Users',cmd)
        bootstrap=(PROJECT_ROOT/'scripts/start-product.ps1').read_text()
        self.assertIn('HORINGSKLAR_PYTHON',bootstrap);self.assertIn('No accessible CPython',bootstrap)
