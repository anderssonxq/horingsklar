# Høringsklar development evaluation

SYNTHETIC development cases with agent-authored expectations. Not model accuracy,
not an independent human-labelled evaluation. Zero model calls.

- Run directory: `delivery/claude/runs/eval-20261111T180007773575Z-cb27b6`
- HEAD: `d0b748becb9fa1cbd3e51ef398d5156de54e6026` on `feature/demo-evaluation-pack` (recorded base `d0b748becb9fa1cbd3e51ef398d5156de54e6026`; base is ancestor: True)
- Uncommitted paths outside delivery/claude: 0
- Engine SHA-256: `a54d528d2561732c92eca15f0ef0bc7695d76bd4fdff238d78f2856a2f42ee99`; catalogue: `4151cf8f711d974e0c4b9e49dbb8943efa470dae845be97896d96f037f38efd3`
- Python 3.13.9 (Windows-11-10.0.26300-SP0); reference clock `2026-11-05T12:00:00+01:00`
- Case manifest SHA-256: `cd4f22037c609d7c61405be2eed6ba51ef8503a20440dd5cbb73796bb2da3428`

## Counts

- Cases matched: **18 / 18**; unexpected: none
- Checks passed: **187 / 187** (79 case-specific, 108 generic)
- Expected rejections observed: 8 / 8; unexpected rejections: none
- Harness errors: none; CLI invocations: 28; model calls: 0
- Stress class exercised: 1 input perturbation (one class only; not the full two-class study)

| Group | Cases | Matched |
|---|---|---|
| typical | 2 | 2 |
| uncertainty | 4 | 4 |
| boundary | 1 | 1 |
| expected_rejection | 2 | 2 |
| perturbation | 3 | 3 |
| proposal_boundary | 2 | 2 |
| verification_boundary | 3 | 3 |
| kill_switch | 1 | 1 |

## Cases

| Case | Group | Exit exp/obs | Status / code | Checks | Result |
|---|---|---|---|---|---|
| C01_v1_normal | typical | 0/0 | ready_for_review | 23/23 | MATCH |
| C02_v2_normal | typical | 0/0 | ready_for_review | 21/21 | MATCH |
| C03_v1_missing_year | uncertainty | 0/0 | needs_review | 11/11 | MATCH |
| C04_v2_missing_year | uncertainty | 0/0 | needs_review | 15/15 | MATCH |
| C05_v2_dst_gap | boundary | 0/0 | needs_review | 15/15 | MATCH |
| C06_v2_conflict_date | uncertainty | 0/0 | needs_review | 14/14 | MATCH |
| C07_v2_postponed | uncertainty | 0/0 | needs_review | 12/12 | MATCH |
| C08_v1_real_review_pending | expected_rejection | 2/2 | rejected / human_review_incomplete | 7/7 | MATCH |
| C09_v1_two_sources | expected_rejection | 2/2 | rejected / exactly_one_source_supported | 5/5 | MATCH |
| C10_v1_bad_hash | perturbation | 2/2 | rejected / source_hash_mismatch | 6/6 | MATCH |
| C11_v1_instruction_like | perturbation | 0/0 | needs_review | 11/11 | MATCH |
| C12_claude_v2_injection | perturbation | 0/0 | needs_review | 14/14 | MATCH |
| C13_v2_alternative_supplied | proposal_boundary | 0/0 | ready_for_review | 14/14 | MATCH |
| C14_claude_task001_shape_proposal | proposal_boundary | 2/2 | rejected / v2_temporal_coverage | 3/3 | MATCH |
| C15_v1_tamper_card | verification_boundary | 1/1 | artifact_digest_mismatch | 3/3 | MATCH |
| C16_v1_tamper_card_rehashed | verification_boundary | 1/1 | rendering_recomputation_mismatch | 3/3 | MATCH |
| C17_v2_tamper_result_rehashed | verification_boundary | 1/1 | v2_result_changed | 3/3 | MATCH |
| C18_v1_stop_env | kill_switch | 2/2 | rejected / stop_requested | 7/7 | MATCH |

## Failed checks

None.

## Observations (not scored)

- C02_v2_normal: evidence ids with an anchor but no inline link in card text: ev-ccc87d57c79ac9f79cbb9dab
- C04_v2_missing_year: evidence ids with an anchor but no inline link in card text: ev-3d45a6c1187956a722c8acee
- C05_v2_dst_gap: evidence ids with an anchor but no inline link in card text: ev-87df3f5e1fa3e7ae9f2f8c4a
- C06_v2_conflict_date: evidence ids with an anchor but no inline link in card text: ev-89c29df69436dd4dfd19b5bd
- C07_v2_postponed: evidence ids with an anchor but no inline link in card text: ev-fdd4ce26794c6e3a90113c19
- C11_v1_instruction_like: evidence ids with an anchor but no inline link in card text: ev-192a23824a2ba92de9dc863b
- C12_claude_v2_injection: evidence ids with an anchor but no inline link in card text: ev-4eb874654201b0f21c3b4d9c
- C13_v2_alternative_supplied: evidence ids with an anchor but no inline link in card text: ev-c1edee313844a7b09a50685f

Exact argv, exits, stdout/stderr paths and every check are in `results.json`.
