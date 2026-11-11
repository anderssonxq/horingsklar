"""Bounded synthetic proposal-contract audit; no model or human evaluation."""
import argparse
import copy
import json
import platform
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    project = args.project.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(project))
    from horingsklar import v2
    from horingsklar.v2_io import run
    from horingsklar.common import Failure, read_json, write_json, reference_clock

    clock_text = '2026-11-05T12:00:00+01:00'
    book = v2.ledger(read_json(project/'fixtures/v2/normal.json'), reference_clock(clock_text))
    original = v2.baseline(book)
    original['method'] = v2.METHODS[1]
    cases = []

    def add(name, edit, valid=False, wrapper=False):
        p = copy.deepcopy(original)
        edit(p)
        cases.append((name, p, valid, wrapper))

    add('valid_supplied_control', lambda p: None, True, True)
    add('valid_optional_abstentions', lambda p: p.update(audience=[], event_audience=[], case_reference=[], subject=None), True)
    add('valid_different_event_role', lambda p: next(x for x in p['temporal'] if x['role']=='meeting').update(role='webinar'), True)
    for value in (True, 2.0, '2', None, [], {}):
        add('version_'+repr(value), lambda p,v=value: p.update(schema_version=v))
    for field in ('method','binding','temporal','audience','event_audience','case_reference'):
        for idx,value in enumerate((None, 7, {}, '')):
            add(field+'_type_'+str(idx), lambda p,f=field,v=value: p.update({f:v}))
    add('unknown_top_field', lambda p: p.update(invented_date='2026-01-01'), wrapper=True)
    add('binding_extra_field', lambda p: p['binding'].update(extra=True))
    add('binding_wrong_clock', lambda p: p['binding'].update(reference_clock='2026-11-06T12:00:00+01:00'))
    add('temporal_missing_candidate', lambda p: p['temporal'].pop(), wrapper=True)
    add('temporal_duplicate_candidate', lambda p: p['temporal'].append(copy.deepcopy(p['temporal'][0])), wrapper=True)
    add('temporal_wrong_kind', lambda p: p['temporal'][0].update(id=p['audience'][0]))
    add('temporal_unknown_field', lambda p: p['temporal'][0].update(value='2026-11-20'))
    for field in ('id','role','reason'):
        for idx,value in enumerate((7, False, [], {})):
            add('temporal_'+field+'_type_'+str(idx), lambda p,f=field,v=value: p['temporal'][0].update({f:v}))
    for field in ('audience','event_audience','case_reference'):
        add(field+'_nonstring_id', lambda p,f=field: p.update({f:[False]}))
        add(field+'_wrong_kind', lambda p,f=field: p.update({f:[p['temporal'][0]['id']]}))
        add(field+'_duplicate', lambda p,f=field: p.update({f:p[f]*2}))
        add(field+'_unknown_id', lambda p,f=field: p.update({f:['ev-'+'0'*24]}))
    passages = [c['id'] for c in book['candidates'] if c['kind']=='passage']
    add('audience_cardinality_two_distinct', lambda p: p.update(audience=passages[:2]), wrapper=True)
    add('audience_conflicting_roles', lambda p: p.update(event_audience=p['audience']), wrapper=True)
    for idx,value in enumerate((False, [], '', 7)):
        add('subject_type_'+str(idx), lambda p,v=value: p.update(subject=v))
    for field in ('id','category'):
        for idx,value in enumerate((None, 7, False, [], {})):
            add('subject_'+field+'_type_'+str(idx), lambda p,f=field,v=value: p['subject'].update({f:v}))
    add('subject_unknown_category', lambda p: p['subject'].update(category='not_a_catalogue_category'), wrapper=True)
    add('subject_unsupported_category', lambda p: p['subject'].update(category='transport'))
    add('subject_wrong_kind', lambda p: p['subject'].update(id=p['temporal'][0]['id']))
    add('subject_unknown_field', lambda p: p['subject'].update(label='Invented label'))

    records = []
    for name, proposal, expected_valid, wrapper in cases:
        record = {'case':name, 'expected_valid':expected_valid}
        try:
            v2.validate_proposal(book, proposal)
            record['accepted'] = True
        except Failure as exc:
            record.update(accepted=False, failure_code=str(exc))
        except Exception as exc:
            record.update(accepted=False, unexpected_exception=type(exc).__name__)
        if wrapper:
            folder = out/name
            folder.mkdir()
            write_json(folder/'proposal.json', proposal)
            try:
                directory, status, failure = run(project/'fixtures/v2/normal.json', folder/'run', clock_text, folder/'proposal.json')
                record['wrapper'] = {'status':status, 'failure_code':failure, 'directory':str(directory),
                    'decision_saved':(directory/'decision.json').exists(), 'result_saved':(directory/'result.json').exists(),
                    'failure_saved':(directory/'failure.json').exists()}
            except Exception as exc:
                record['wrapper'] = {'unexpected_exception':type(exc).__name__}
        records.append(record)
    mismatches = [r for r in records if r['accepted'] != r['expected_valid'] or 'unexpected_exception' in r or 'unexpected_exception' in r.get('wrapper',{})]
    report = {'classification':'SYNTHETIC_DEVELOPMENT_AUDIT', 'project':str(project), 'python':platform.python_version(),
        'platform':platform.platform(), 'argv':sys.argv, 'count':len(records), 'mismatches':mismatches, 'observations':records}
    write_json(out/'summary.json', report)
    print(json.dumps({'cases':len(records), 'valid_controls':sum(r['expected_valid'] for r in records),
        'invalid_cases':sum(not r['expected_valid'] for r in records), 'mismatches':mismatches}, indent=2))


if __name__ == '__main__':
    main()
