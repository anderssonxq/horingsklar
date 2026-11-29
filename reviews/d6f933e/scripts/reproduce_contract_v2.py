"""Synthetic development diagnostics for the d6f933e v2 contract review.

This is an observation script, not human evaluation or a final acceptance gate.
It preserves the application and existing fixtures/evidence. All writes are fresh.
"""
from __future__ import annotations

import argparse
import copy
import json
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    project = args.project.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(project))

    from horingsklar.annotations import agree
    from horingsklar.common import Failure, read_json, write_json, text_hash, sha
    from horingsklar.scoring import compare_prediction
    from horingsklar.v2_io import run
    from horingsklar.verify import verify

    clock = '2026-11-05T12:00:00+01:00'
    commands = []
    observations = []

    def cli(name, argv):
        full = [sys.executable, '-X', 'utf8', '-m', 'horingsklar', *map(str, argv)]
        proc = subprocess.run(full, cwd=project, capture_output=True, encoding='utf-8', timeout=30)
        (out / (name + '.stdout.txt')).write_text(proc.stdout, encoding='utf-8')
        (out / (name + '.stderr.txt')).write_text(proc.stderr, encoding='utf-8')
        commands.append({'name': name, 'argv': full, 'cwd': str(project), 'exit': proc.returncode})
        write_json(out / 'commands.json', commands)
        return proc

    normal, status, failure = run(project / 'fixtures/v2/normal.json', out / 'normal-run', clock)
    assert failure is None and status == 'ready_for_review'
    normal_verify = verify(normal)
    agreement = out / 'agreement'
    fixture = project / 'fixtures/annotations/normal'
    agree(fixture / 'R1.json', fixture / 'R2.json', fixture / 'adjudication.json', agreement)

    def score_without_extraction(prediction, dest):
        targets = ('horingsklar.v2.ledger', 'horingsklar.v2.resolve',
                   'horingsklar.v2.baseline', 'horingsklar.v2.parts',
                   'horingsklar.evidence.build_ledger')
        patches = [patch(target, side_effect=AssertionError('Unexpected extraction/re-resolution'))
                   for target in targets]
        entered = []
        try:
            for context in patches:
                entered.append(context)
                context.__enter__()
            return compare_prediction(prediction, agreement, dest)
        finally:
            for context in reversed(entered):
                context.__exit__(None, None, None)

    report = score_without_extraction(normal, out / 'normal-score')
    observations.append({'case': 'normal_v2_control', 'verified': normal_verify['verified'],
                         'status': status, 'wrong_asserted_fields': report['wrong_asserted_fields'],
                         'field_outcomes': {r['field']: r['outcome'] for r in report['fields']},
                         'extraction_and_resolution_entrypoints_blocked': True})

    def clone(name):
        directory = out / name / 'prediction'
        shutil.copytree(normal, directory)
        return directory

    def replace_json(directory, filename, transform):
        value = read_json(directory / filename, 2_000_000)
        transform(value)
        write_json(directory / filename, value)
        refresh_hash(directory, filename)

    def refresh_hash(directory, filename):
        manifest = read_json(directory / 'manifest.json', 2_000_000)
        manifest[filename] = sha((directory / filename).read_bytes())
        write_json(directory / 'manifest.json', manifest)

    wrong = clone('wrong_saved_date')
    replace_json(wrong, 'result.json', lambda r: r['deadline']['date'].update(value='2026-11-19'))
    report = score_without_extraction(wrong, out / 'wrong_saved_date' / 'comparison')
    observations.append({'case': 'wrong_but_well_formed_saved_date',
                         'wrong_asserted_fields': report['wrong_asserted_fields'],
                         'deadline': next(r for r in report['fields'] if r['field'] == 'deadline'),
                         'extraction_and_resolution_entrypoints_blocked': True,
                         'expected': 'Score the saved wrong assertion as wrong without repairing it.'})

    old = clone('old_engine_saved_prediction')
    replace_json(old, 'metadata.json', lambda m: m.update(engine_sha256='a' * 64))
    report = score_without_extraction(old, out / 'old_engine_saved_prediction' / 'comparison')
    old_verify = cli('old-engine-full-verify', ['verify', old])
    observations.append({'case': 'old_engine_same_contract_control',
                         'wrong_asserted_fields': report['wrong_asserted_fields'],
                         'historical_score_succeeded': True,
                         'full_verify_exit': old_verify.returncode,
                         'full_verify_stdout': old_verify.stdout.strip(),
                         'extraction_and_resolution_entrypoints_blocked': True})

    cases = [
        ('unsupported_saved_proposal', 'decision.json', lambda d: d.update(schema_version=999)),
        ('wrong_ledger_span', 'ledger.json', lambda b: b['candidates'][0].update(start=b['candidates'][0]['start'] + 1)),
        ('wrong_kind_ledger_value', 'ledger.json', lambda b: next(c for c in b['candidates'] if c['kind'] == 'date').update(value=[])),
    ]
    for name, filename, change in cases:
        directory = clone(name)
        replace_json(directory, filename, change)
        destination = out / name / 'comparison'
        try:
            score_without_extraction(directory, destination)
            exception, code = None, None
        except Exception as exc:
            exception, code = type(exc).__name__, str(exc)
        invalid = destination / 'invalid-prediction.json'
        observations.append({'case': name, 'exception': exception, 'code': code,
                             'invalid_output_retained': invalid.exists(),
                             'ordinary_score_written': (destination / 'comparison.json').exists(),
                             'invalid_record': read_json(invalid) if invalid.exists() else None})

    name = 'duplicate_saved_proposal_key'
    directory = clone(name)
    raw = (directory / 'decision.json').read_text(encoding='utf-8')
    (directory / 'decision.json').write_text(raw.replace('{', '{"schema_version": 2,', 1), encoding='utf-8')
    refresh_hash(directory, 'decision.json')
    destination = out / name / 'comparison'
    try:
        score_without_extraction(directory, destination)
        exception, code = None, None
    except Exception as exc:
        exception, code = type(exc).__name__, str(exc)
    invalid = destination / 'invalid-prediction.json'
    observations.append({'case': name, 'exception': exception, 'code': code,
                         'invalid_output_retained': invalid.exists(),
                         'ordinary_score_written': (destination / 'comparison.json').exists()})

    # Each appended line is nonpersonal, synthetic source data. Ampersands expose
    # the difference between bounded JSON bytes and the escaped rendered card.
    packet = read_json(project / 'fixtures/v2/normal.json')
    packet['packet_id'] = 'synthetic-render-byte-bound'
    source = packet['sources'][0]
    source['text'] += ('Syntetisk avgrensning: ' + '&' * 200 + '\n') * 60
    source['text_sha256'] = text_hash(source['text'])
    packet_file = out / 'render-byte-bound-input.json'
    write_json(packet_file, packet)
    proc = cli('render-byte-bound-run', ['run-v2', packet_file, '--clock', clock,
                                       '--out', out / 'render-byte-bound-runs'])
    record = json.loads(proc.stdout)
    directory = Path(record['directory'])
    verified = cli('render-byte-bound-verify', ['verify', directory])
    observations.append({'case': 'rendered_card_byte_bound',
                         'source_characters': len(source['text']),
                         'packet_bytes': packet_file.stat().st_size,
                         'run_exit': proc.returncode, 'run_result': record,
                         'artifact_bytes': {p.name: p.stat().st_size for p in directory.iterdir()},
                         'verify_exit': verified.returncode,
                         'verify_stdout': verified.stdout.strip(),
                         'expected': 'A successful run should be within saved-artifact read limits, or be rejected with a controlled output-size failure before successful status.'})

    write_json(out / 'observations.json', {
        'classification': 'SYNTHETIC_DEVELOPMENT_REVIEW',
        'project': str(project),
        'python': platform.python_version(), 'platform': platform.platform(),
        'actual_model_calls': 0, 'observations': observations,
    })
    print(json.dumps({'output': str(out), 'cases': len(observations),
                      'rendered_card_observation': observations[-1]}, indent=2))


if __name__ == '__main__':
    main()
