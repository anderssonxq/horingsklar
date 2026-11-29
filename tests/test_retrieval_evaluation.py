"""Agent-authored mechanical evaluator controls, not human gold/model tests."""
import argparse
import copy
import csv
import json
from pathlib import Path
import tempfile
import shutil
import subprocess
import unittest
from unittest.mock import patch
from horingsklar.common import PROJECT_ROOT,Failure,canonical,sha
from horingsklar.pdf_document import passage_id,retrieve,verify_quote
from horingsklar import retrieval_evaluation as ev

FIXTURES=PROJECT_ROOT/'examples/retrieval-evaluation'
PDF=PROJECT_ROOT/'examples/pdf/synthetic-library.pdf'


class RetrievalEvaluation(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.record=self.root/'document.json';self.record.write_bytes((FIXTURES/'synthetic-document.json').read_bytes())
        self.questions=self.root/'questions.json';self.questions.write_bytes((FIXTURES/'synthetic-questions.json').read_bytes())
        self.doc,self.identity=ev.load_document(self.record,PDF)
        self.key,self.cases,self.validation=ev.load_questions(self.questions,self.doc,self.identity)

    def args(self,mode='run',history=()):
        return argparse.Namespace(mode=mode,document=self.record,pdf=PDF,questions=self.questions,out=self.root/'out',historical_run=history)

    def test_nested_export_rejects_parent_git_identity_and_hashes_its_own_privacy_modules(self):
        parent=self.root/'parent'
        subprocess.run(['git','init','-q',str(parent)],check=True)
        subprocess.run(['git','-C',str(parent),'-c','user.name=Fixture','-c','user.email=fixture@example.invalid',
                        'commit','--allow-empty','-qm','synthetic parent'],check=True)
        export=parent/'export'
        identity=ev.code_identity()
        for name in identity['files_sha256']:
            (export/name).parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(PROJECT_ROOT/name,export/name)
        with patch.object(ev,'PROJECT_ROOT',export):
            copied=ev.code_identity()
        self.assertIsNone(copied['git_sha'])
        self.assertIsNone(copied['working_tree_dirty'])
        for name in ('horingsklar/pdf_privacy.py','horingsklar/privacy_patterns.py'):
            self.assertEqual(copied['files_sha256'][name],sha((export/name).read_bytes()))

    def test_portable_fixture_bytes_follow_git_lf_policy_and_exact_record_pin(self):
        for name in ('synthetic-document.json','synthetic-questions.json','question-set-template.json'):
            self.assertNotIn(b'\r\n',(FIXTURES/name).read_bytes())
        self.assertEqual(self.key['document']['record_sha256'],sha((FIXTURES/'synthetic-document.json').read_bytes()))

    def row(self,page,a,b):
        quote=self.doc['pages'][page-1]['text'][a:b]
        row={'document_sha256':self.doc['sha256'],'page':page,'start':a,'end':b,'quote':quote,
            'id':passage_id(self.doc['sha256'],page,a,b,quote)}
        verify_quote(self.doc,row);return row

    def test_calls_production_retrieval_only_with_exact_questions_and_freezes_before_call(self):
        before=[p.read_bytes() for p in (self.record,self.questions,PDF)]
        args=self.args();calls=[]
        def production(doc,question):
            self.assertTrue((args.out/'freeze.json').is_file())
            calls.append(question);return retrieve(doc,question)
        with patch.object(ev,'retrieve',side_effect=production):report=ev.evaluate(args)
        self.assertEqual(calls,[c['question'] for c in self.cases])
        self.assertEqual(before,[p.read_bytes() for p in (self.record,self.questions,PDF)])
        self.assertEqual(report['new_model_requests'],0);self.assertEqual(report['token_preparation_requests'],0)
        freeze=json.loads((args.out/'freeze.json').read_bytes())
        self.assertEqual(freeze['source']['document_sha256'],sha(PDF.read_bytes()))
        self.assertEqual(freeze['question_set']['question_set_sha256'],sha(self.questions.read_bytes()))
        self.assertEqual(freeze['expected_evidence'],self.cases)
        for row in report['cases']:
            self.assertEqual(row['selection'],ev.selected_rows(self.doc,retrieve(self.doc,row['question'])))
            self.assertLessEqual(row['selected_passage_count'],6);self.assertLessEqual(row['selected_character_total'],7000)
            self.assertGreaterEqual(row['retrieval_seconds'],0)
        with (args.out/'cases.csv').open(encoding='utf-8-sig',newline='') as f:
            exported=list(csv.DictReader(f))
        self.assertEqual([r['question'] for r in exported],calls)
        self.assertEqual([r['status'] for r in exported],[c['status'] for c in self.cases])

    def test_provisional_status_is_unassessable_regardless_of_evidence_origin(self):
        for origin,human in [('synthetic_control','unverified'),('provisional','unverified'),('human_key','verified')]:
            case=copy.deepcopy(self.cases[0]);case.update(status='provisional',expected_evidence_origin=origin)
            case['human_verification']={'status':human}  # In-memory status control, not an attestation.
            score=ev.assess(case,retrieve(self.doc,case['question']),'synthetic_controls')
            self.assertFalse(score['assessable']);self.assertEqual(score['exclusion'],'provisional_case')
            self.assertIsNone(score['expected_page_hit']);self.assertIsNone(score['requirements_total'])
            self.assertIsNone(score['all_components_covered']);self.assertIsNone(score['components'][0]['covered'])

    def header_key(self,text,quote):
        # Original in-memory page double: test the actual downstream source-span
        # binding/guard, without preparing/admitting a PDF or claiming review.
        doc=copy.deepcopy(self.doc);doc['pages'][0]['text']=text;doc['metadata']={}
        key=copy.deepcopy(self.key);case=copy.deepcopy(self.cases[0]);key['cases']=[case]
        case['question']='Hvilken type offentlig planreferanse er oppgitt?'
        case['components']=[{'id':'reference','expected_answer':'En eksplisitt merket planreferanse.',
            'qualifications':[],'evidence_requirements':[{'alternatives':[{'page':1,'quote':quote,'start':text.index(quote),'end':text.index(quote)+len(quote)}]}]}]
        return doc,key

    def test_bound_plan_header_quote_uses_existing_pdf_context_policy_only(self):
        for number in ('20250002','20180473','19991234'):
            text='PLAN-ID: '+number+'\nDette er en syntetisk planreferanse.'
            doc,key=self.header_key(text,'PLAN-ID: '+number);before=canonical(doc)
            self.questions.write_bytes(canonical(key))
            ev.pdf_privacy_backstop({'metadata':doc['metadata'],'pages':doc['pages']})
            _,cases,_=ev.load_questions(self.questions,doc,self.identity)
            self.assertEqual(cases[0]['components'][0]['evidence_requirements'][0]['alternatives'][0]['quote'],'PLAN-ID: '+number)
            self.assertEqual(canonical(doc),before)
        with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):ev.privacy_backstop('PLAN-ID: 20250002')

    def test_bound_quote_exception_does_not_cover_ambiguous_numbers_contacts_or_key_prose(self):
        for text,quote in [('Referanse 20250002.','20250002'),
            ('PLAN-ID 20250002\nSyntetisk tekst.','20250002'),
            ('PLAN-ID: 20250002\nTelefon: 91234567.','PLAN-ID: 20250002'),
            ('PLAN-ID: 20250002\nKontakt: kontroll@example.invalid.','PLAN-ID: 20250002')]:
            doc,key=self.header_key(text,quote);self.questions.write_bytes(canonical(key))
            with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):ev.load_questions(self.questions,doc,self.identity)
        for field in ('question','expected_answer','qualification','extra_span_prose','metadata'):
            doc,key=self.header_key('PLAN-ID: 20250002\nSyntetisk planreferanse.','PLAN-ID: 20250002')
            case=key['cases'][0];component=case['components'][0]
            if field=='question':case['question']='Kontakt kontroll@example.invalid?'
            elif field=='expected_answer':component['expected_answer']='Referansen er 20250002.'
            elif field=='qualification':component['qualifications']=['Ring 91234567.']
            elif field=='metadata':doc['metadata']={'/Title':'kontroll@example.invalid'}
            else:component['evidence_requirements'][0]['alternatives'][0]['note']='kontroll@example.invalid'
            self.questions.write_bytes(canonical(key))
            with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):ev.load_questions(self.questions,doc,self.identity)

    def test_csv_retains_case_status_in_validation_and_run_exports(self):
        key=copy.deepcopy(self.key);key['cases'][2]['status']='newly_frozen'
        self.questions.write_bytes(canonical(key))
        for mode in ('validate','run'):
            args=self.args(mode);args.out=self.root/mode;ev.evaluate(args)
            with (args.out/'cases.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
            self.assertEqual(rows[0]['status'],'development_regression')
            self.assertEqual(rows[2]['status'],'newly_frozen')

    def test_page_hit_with_wrong_text_is_not_required_source_coverage(self):
        case=self.cases[0];rows=[self.row(2,0,len('Forslaget ved biblioteket'))]
        score=ev.assess(case,rows,'synthetic_controls')
        self.assertTrue(score['expected_page_hit']);self.assertFalse(score['all_components_covered'])
        self.assertEqual(score['requirements_covered'],0)

    def test_multipart_partial_vs_all_required_components_and_qualifications(self):
        case=next(c for c in self.cases if c['category']=='multipart')
        all_rows=retrieve(self.doc,case['question']);partial=[r for r in all_rows if r['page']==2]
        a=ev.assess(case,partial,'synthetic_controls');b=ev.assess(case,all_rows,'synthetic_controls')
        self.assertEqual([c['covered'] for c in a['components']],[True,False])
        self.assertEqual(a['requirements_covered'],2);self.assertEqual(a['requirements_total'],6)
        self.assertFalse(a['all_components_covered']);self.assertTrue(b['all_components_covered'])
        self.assertEqual(b['requirements_covered'],6)

    def test_alternative_spans_are_or_but_requirements_are_all_required(self):
        # Mechanical OR control using two exact stored spans; no semantic-equivalence claim.
        case=copy.deepcopy(self.cases[0]);c=case['components'][0]
        first=c['evidence_requirements'][0]['alternatives'][0]
        second=c['evidence_requirements'][1]['alternatives'][0]
        c['evidence_requirements']=[{'alternatives':[first,second]}]
        rows=[self.row(second['page'],second['start'],second['end'])]
        score=ev.assess(case,rows,'synthetic_controls')
        self.assertEqual([s['covered'] for s in score['components'][0]['evidence_requirements'][0]['alternatives']],[False,True])
        self.assertTrue(score['all_components_covered']);self.assertEqual(score['requirements_total'],1)

    def test_adjacent_selected_intervals_can_cover_span_but_a_gap_cannot(self):
        span=self.cases[0]['components'][0]['evidence_requirements'][0]['alternatives'][0]
        a=span['start'];b=span['end'];middle=(a+b)//2
        contiguous=[self.row(2,a,middle),self.row(2,middle,b)]
        gapped=[self.row(2,a,middle),self.row(2,middle+1,b)]
        self.assertTrue(ev.span_covered(span,contiguous));self.assertFalse(ev.span_covered(span,gapped))

    def test_source_hash_record_hash_scope_and_original_mapping_cannot_be_swapped(self):
        for field,value in [('document_sha256','f'*64),('record_sha256','f'*64),('original_sha256','f'*64),('physical_pages',[1,2]),('original_pages',[4,7,8])]:
            with self.subTest(field=field):
                key=copy.deepcopy(self.key);key['document'][field]=value;self.questions.write_bytes(canonical(key))
                with self.assertRaisesRegex(Failure,'evaluation_question_document_binding'):
                    ev.load_questions(self.questions,self.doc,self.identity)
        wrong=self.root/'wrong.pdf';wrong.write_bytes(b'%PDF wrong synthetic bytes')
        with self.assertRaisesRegex(Failure,'evaluation_document_hash'):ev.load_document(self.record,wrong)

    def test_unknown_and_unverified_human_gold_are_not_assessable_and_run_is_blocked(self):
        case=copy.deepcopy(self.cases[0]);case['expected_evidence_origin']='provisional'
        self.assertFalse(ev.assess(case,retrieve(self.doc,case['question']),'synthetic_controls')['assessable'])
        unknown=next(c for c in self.cases if c['answerability']=='unknown')
        self.assertIsNone(ev.assess(unknown,[],'synthetic_controls')['expected_page_hit'])
        key=copy.deepcopy(self.key);key.update(purpose='human_evaluation',status='frozen');key['cases']=[case]
        self.questions.write_bytes(canonical(key));args=self.args('validate')
        with patch.object(ev,'retrieve',side_effect=AssertionError('Validation must not retrieve')):
            report=ev.evaluate(args)
        self.assertFalse(report['validation']['run_allowed'])
        args=self.args();args.out=self.root/'blocked'
        with self.assertRaisesRegex(Failure,'evaluation_key_not_frozen_or_verified'):ev.evaluate(args)
        self.assertFalse(args.out.exists());self.assertEqual(key['cases'][0]['human_verification']['status'],'unverified')

    def test_paired_typos_keep_both_results_without_counting_independent_base_questions(self):
        report=ev.evaluate(self.args());pairs=report['paired_robustness'];metrics=report['metrics']
        self.assertEqual(pairs['base_family_count'],5);self.assertEqual(pairs['pair_count'],1)
        self.assertEqual(pairs['pairs'][0]['base_id'],'reading-room');self.assertEqual(pairs['pairs'][0]['typo_id'],'reading-room-typo')
        self.assertEqual(metrics['human_verified']['base_questions']['assessable'],0)
        self.assertEqual(metrics['synthetic_controls']['base_questions']['assessable'],3)
        self.assertEqual(metrics['synthetic_controls']['typo_variants']['assessable'],1)
        unsupported=next(c for c in report['cases'] if c['id']=='cost')
        self.assertFalse(unsupported['coverage']['assessable'])
        self.assertIsNone(unsupported['coverage']['all_components_covered'])
        self.assertNotIn('correct_abstention',unsupported)

    def test_existing_output_refused_and_ambiguous_quote_needs_offsets(self):
        args=self.args('validate');args.out.mkdir();kept=args.out/'keep.txt';kept.write_text('keep')
        with self.assertRaisesRegex(Failure,'evaluation_output_exists'):ev.evaluate(args)
        self.assertEqual(kept.read_text(),'keep')
        with self.assertRaisesRegex(Failure,'evaluation_span_offsets_required'):
            ev.resolve_span(self.doc,{'page':2,'quote':'biblioteket','start':None,'end':None},[2])

    def test_historical_initial_and_final_context_are_separate_not_a_fresh_answer(self):
        case=next(c for c in self.cases if c['category']=='multipart');rows=retrieve(self.doc,case['question'])
        history=self.root/'original-synthetic-history-control';history.mkdir()
        retained=[r for r in rows if r['page']==2]
        values={'question':{'document_sha256':self.doc['sha256'],'question':case['question']},
            'result':{'document_sha256':self.doc['sha256'],'retrieved_passage_ids':[r['id'] for r in retained],'citations':[]},
            'retrieval':{'passages':rows},'metadata':{'fixture_note':'Agent-authored saved-context double; no model or human review.'}}
        for name,value in values.items():(history/(name+'.json')).write_bytes(canonical(value))
        source={p.name:p.read_bytes() for p in history.iterdir()}
        report=ev.evaluate(self.args(history=[case['id']+'='+str(history)]))
        row=next(r for r in report['cases'] if r['id']==case['id']);audit=row['historical_audit']
        self.assertTrue(row['coverage']['all_components_covered'])
        self.assertFalse(audit['final_context_coverage']['all_components_covered'])
        self.assertIsNone(audit['historical_code_sha']);self.assertEqual(len(audit['initial_selected_passages']),2)
        self.assertEqual(len(audit['final_context_passages']),1);self.assertFalse(audit['sent_messages_binding_checked'])
        self.assertEqual(source,{p.name:p.read_bytes() for p in history.iterdir()})

    def test_optional_index_reconstruction_is_explicit_and_does_not_write_record(self):
        record=json.loads(self.record.read_bytes());record.pop('passages');self.record.write_bytes(canonical(record));raw=self.record.read_bytes()
        doc,identity=ev.load_document(self.record,PDF)
        self.assertTrue(doc['passages']);self.assertEqual(self.record.read_bytes(),raw)
        self.assertEqual(identity['index_kind'],'constructed_in_memory_with_production_passages')
