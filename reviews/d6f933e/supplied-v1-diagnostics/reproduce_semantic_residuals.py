"""Artificial development probes for the d88d6c8 repair review; no human gold."""
from __future__ import annotations
import argparse
import copy
import json
import platform
import sys
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--project', required=True, type=Path)
parser.add_argument('--out', required=True, type=Path)
args = parser.parse_args()
PROJECT = args.project.resolve()
OUT = args.out.resolve()
OUT.mkdir(parents=True, exist_ok=False)
sys.path.insert(0, str(PROJECT))
from horingsklar.common import read_json, text_hash, write_json
from horingsklar.pipeline import run
from horingsklar.verify import verify

CLOCK = '2026-11-05T12:00:00+01:00'
BASE = read_json(PROJECT / 'fixtures/normal.json')
DEADLINE = 'Høringsfrist: 20. november 2026 kl. 14.00.'
AUDIENCES = 'Høringsinstanser: Kommuner og frivillige organisasjoner i Innlandet, inkludert lokale biblioteklag.\nFolkemøtet er åpent for alle interesserte.'
REFERENCE = 'Saksnummer: 2026/123.'
CASES = [
    ('normal_control', [], 'control', 'Normal synthetic notice should remain useful.'),
    ('repaired_negation_control', [(DEADLINE, 'Høringsfrist: 20. november 2026 kl. 14.00 er ikke lenger gyldig.\nFristen blir kunngjort senere.')], 'deadline', 'The supplied negation-after-date defect should remain withheld.'),
    ('postponed_after_date', [(DEADLINE, 'Høringsfrist: 20. november 2026 kl. 14.00 er utsatt.\nNy frist blir kunngjort senere.')], 'deadline', 'A date explicitly postponed is not established as the current deadline.'),
    ('parenthetical_invalid_deadline', [(DEADLINE, 'Høringsfrist: 20. november 2026 kl. 14.00 (utgått).\nNy frist blir kunngjort senere.')], 'deadline', 'A date explicitly marked expired/withdrawn is not established as the current deadline.'),
    ('event_scope_prefix', [(AUDIENCES, 'På folkemøtet inviteres deltakerne til å gi uttalelse.')], 'audience', 'An invitation scoped to participants speaking at the meeting does not establish a consultation audience.'),
    ('event_scope_suffix', [(AUDIENCES, 'Kun møtedeltakerne inviteres til å gi uttalelse på folkemøtet.')], 'audience', 'Only meeting participants are invited to speak at the meeting; the consultation audience is not established.'),
    ('cross_reference_intervening_words', [(REFERENCE, 'Se også vedtaket i sak 2025/456.')], 'case_reference', 'An explicit see-also reference with intervening words does not establish the current case reference.'),
    ('valid_deadline_unrelated_negation', [(DEADLINE, 'Det kommer ikke påminnelse; ' + DEADLINE)], 'control', 'Unrelated negation across a semicolon should not suppress a valid deadline.'),
    ('valid_consultation_invitation', [(AUDIENCES, 'Kommuner inviteres til å sende høringssvar.\nFolkemøtet er åpent for alle interesserte.')], 'control', 'A genuine consultation invitation should remain known.'),
    ('valid_current_with_simple_cross_reference', [(REFERENCE, 'Saksnummer: 2026/123; Se også sak 2025/456.')], 'control', 'The current reference should remain useful alongside a straightforward cross-reference.'),
]

observations = []
for name, edits, target, rationale in CASES:
    case = OUT / name
    case.mkdir(parents=True, exist_ok=False)
    packet = copy.deepcopy(BASE)
    packet['packet_id'] = 'independent_' + name
    source = packet['sources'][0]
    for before, after in edits:
        if source['text'].count(before) != 1:
            raise RuntimeError('Ambiguous source mutation')
        source['text'] = source['text'].replace(before, after, 1)
    source['text_sha256'] = text_hash(source['text'])
    source['locator'] = 'Original artificial review variation; not a real consultation or human annotation.'
    input_path = case / 'input.json'
    write_json(input_path, packet)
    directory, status, failure = run(input_path, case / 'outputs', CLOCK)
    result = read_json(directory / 'result.json')
    ledger = read_json(directory / 'ledger.json')
    verification = verify(directory)
    write_json(case / 'verify.json', verification)
    selected = result[target] if target != 'control' else None
    observed = {
        'case': name,
        'classification': 'ARTIFICIAL_DEVELOPMENT',
        'expected_interpretation': rationale,
        'target': target,
        'run_directory': str(directory),
        'status': status,
        'failure': failure,
        'deadline': result['deadline'],
        'audience': result['audience'],
        'case_reference': result['case_reference'],
        'event_audience': result['event_audience'],
        'verification': verification,
        'target_still_asserted_known': target != 'control' and selected['state'] == 'known' and selected['value'] is not None,
        'candidate_roles': [{'kind': c['kind'], 'quote': c['quote'], 'role': c['role'], 'problem': c['problem']} for c in ledger['candidates'] if c['kind'] in ('date', 'audience', 'reference')],
    }
    observations.append(observed)
    print(json.dumps({'case': name, 'status': status, 'target': target, 'target_still_asserted_known': observed['target_still_asserted_known'], 'verification': verification['verified']}, ensure_ascii=False))

write_json(OUT / 'observations.json', {
    'classification': 'ARTIFICIAL_DEVELOPMENT',
    'snapshot': 'd88d6c800bb7272338e23bab5d25c9c9fe8a4a62',
    'command_argv': [sys.executable, *sys.argv],
    'environment': {'python': platform.python_version(), 'platform': platform.platform()},
    'observations': observations,
})
