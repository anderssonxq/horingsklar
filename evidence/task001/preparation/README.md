# Task001 preparation / setup blocker checkpoint

No real completion was reserved, sent or completed. No assets were downloaded
or loaded. The two pinned files were absent, with restricted command networking.
The real runtime backend is deliberately unavailable until its prerequisites can
be inspected. Actual tokens, generation/startup timing and runtime stop reason
are null. The preserved outcome is pinned_assets_missing_or_mismatched.

Final mock acceptance: qwen-preparation-20261111T152337431040Z (exit 0).
- 16 focused unit tests passed; mocks only.
- qwen-prepare exit 2: expected fixed setup blocker.
- qwen-mock-replay exit 0: zero new/zero historical model calls, MOCK_TEST.
- tampered mock card replay exit 1: development_artifact_digest.

Final clean-export command: scripts/check_clean_export.py --tree
1d84fb10b73885f4aebac73ccbe1fd6f1ed8d7a2 (exit 0). It executes checkpoint B
inside a temporary export with no diagnostic scripts in its parent directory.
89 unit tests, Phase1 acceptance, annotation acceptance, review probes, original
semantic/contract diagnostics and v2 acceptance all passed, exit 0.
144 nested logs/summaries retained; original runs remain under runs/.

This is artificial mock and synthetic setup evidence, not a real-model result,
accuracy measurement, human evaluation, held-out experiment or speed comparison.
Exact argv/cwd/exit results are in commands.json and check.json below.
The download helper was syntax-checked only, never executed. See docs/TASK001.md.
