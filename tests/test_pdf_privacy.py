"""Original synthetic policy controls; no real document or model request."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from horingsklar.admission import privacy_backstop
from horingsklar.common import PROJECT_ROOT,Failure,canonical,sha
from horingsklar.pdf_privacy import pdf_privacy_backstop,pdf_prose_backstop,pdf_input_backstop,PrivacyPatternFailure,safe_diagnostics
from horingsklar.pdf_document import passages,verify_quote,review_spec
from horingsklar.pdf_answer import resolve,answer
from horingsklar.product import ProductService,RequestStop
from horingsklar import retrieval_evaluation as ev
from test_pdf_feature import PdfModel


def document(text):
    doc={'id':'synthetic','sha256':sha(b'original synthetic bytes'),'metadata':{},
         'pages':[{'number':1,'printed_label':'i','text':text,'readable':True}]}
    doc['passages']=passages(doc)
    return doc


class PdfPrivacy(unittest.TestCase):
    def test_original_false_positive_and_exact_variants_all_three_prose_paths(self):
        for expression in ('Annen mobil forbrenning','MOBIL FORBRENNING','mobil\nforbrenning','mobil\u00a0forbrenning','mobil \t\r\nforbrenning'):
            with self.subTest(expression=expression):
                with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):privacy_backstop(expression)
                doc=document(expression+'.');before=canonical(doc);rows=doc['passages']
                pdf_privacy_backstop(doc);pdf_prose_backstop('Hva sier teksten om '+expression+'?','question')
                raw=canonical({'points':[{'text':expression+'.','evidence':[rows[0]['id']]}]})
                result=resolve(raw,doc,rows)
                self.assertEqual(result['points'][0]['text'],expression+'.')
                self.assertEqual(result['citations'],[verify_quote(doc,rows[0])])
                self.assertEqual(canonical(doc),before)
                self.assertEqual(result['original_points'],json.loads(raw)['points'])

    def test_remaining_hits_in_same_prose_and_near_misses_are_not_exempt(self):
        for text in ('mobil','mobil-forbrenning','mobil forbrenningen','mobil forbrenning og mobil',
                     'mobil forbrenning. Telefon','mobil forbrenning: 91234567',
                     'mobil forbrenning. syntetisk@example.test','mobil forbrenning. Foto: utvikling'):
            with self.subTest(text=text):
                for check in (lambda:pdf_privacy_backstop(document(text)),lambda:pdf_prose_backstop(text,'question'),
                              lambda:resolve(canonical({'points':[{'text':text,'evidence':[document(text)['passages'][0]['id']]}]}),document(text),document(text)['passages'])):
                    with self.assertRaisesRegex(PrivacyPatternFailure,'privacy_pattern_flagged'):check()

    def test_nonprose_contexts_and_notice_remain_generic(self):
        text='mobil forbrenning'
        for field in ('metadata','label'):
            doc=document('Original syntetisk prosa.')
            if field=='metadata':doc['metadata']={'/Title':text}
            else:doc['pages'][0]['printed_label']=text
            with self.assertRaisesRegex(PrivacyPatternFailure,'privacy_pattern_flagged'):pdf_privacy_backstop(doc)
        for check in (lambda:pdf_input_backstop(text,'filename'),lambda:privacy_backstop(text),
                      lambda:review_spec({'filename':'local.pdf','coverage':text,'review_confirm':True,'is_excerpt':True})):
            with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):check()
        # PLAN-ID is only a page/header validation view, never question prose.
        pdf_privacy_backstop(document('PLAN-ID: 20180473\nAnnen mobil forbrenning.'))
        with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):pdf_prose_backstop('PLAN-ID: 20180473','question')

    def test_question_path_accepts_technical_prose_and_rejects_before_model_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'document.pdf').write_bytes(b'original synthetic bytes')
            doc=document('Annen mobil forbrenning.');doc['directory']=str(root)
            service=ProductService(root,PdfModel(root))
            # Retrieval double returns no support: exercise actual question check,
            # storage and insufficient-support path without any model boundary.
            with patch('horingsklar.pdf_answer.retrieve',return_value=[]),patch.object(service.model,'start',side_effect=AssertionError('no model')):
                value=answer(service,doc,'Hva sier teksten om mobil forbrenning?',RequestStop(root=root))
                self.assertEqual(value['metadata']['status'],'saved');self.assertTrue(value['result']['insufficient_support'])
                rejected=answer(service,doc,'mobil forbrenning, telefon?',RequestStop(root=root))
                self.assertEqual(rejected['metadata']['failure_code'],'privacy_pattern_flagged')
                self.assertEqual(rejected['metadata']['privacy_diagnostics']['items'][0]['location'],'question')
                self.assertFalse(Path(rejected['directory']).exists());self.assertEqual(service.model.calls,0)

    def test_rejected_answer_point_reports_only_fixed_diagnostics_in_failure_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'document.pdf').write_bytes(b'original synthetic bytes')
            doc=document('Annen mobil forbrenning.');doc['directory']=str(root)
            service=ProductService(root,PdfModel(root));row=doc['passages'][0]
            raw=canonical({'points':[{'text':'mobil forbrenning. secret@example.test','evidence':[row['id']]}]})
            # Replay an original synthetic response at the service boundary;
            # no model completion, tokenizer request or journal intent.
            def replay(stage,chat,schema,validator,*args,**kwargs):return validator(raw)
            with patch.object(service,'completion',side_effect=replay):
                value=answer(service,doc,'Hva sier teksten om mobil forbrenning?',RequestStop(root=root))
            self.assertIsNone(value['result']);meta=value['metadata']
            self.assertEqual(meta['failure_code'],'privacy_pattern_flagged')
            self.assertEqual(meta['privacy_diagnostics']['items'],[{'category':'email_pattern','location':'answer_point','count':1}])
            self.assertNotIn('secret',json.dumps(meta));self.assertEqual(meta['model_calls'],0)
            self.assertEqual(service.model.calls,0);self.assertFalse(list(root.rglob('request-intent.json')))

    def test_evaluator_known_prose_only_exact_context_and_provisional_gates(self):
        base=PROJECT_ROOT/'examples/retrieval-evaluation'
        doc,identity=ev.load_document(base/'synthetic-document.json',PROJECT_ROOT/'examples/pdf/synthetic-library.pdf')
        key=json.loads((base/'synthetic-questions.json').read_bytes());case=key['cases'][0];key['cases']=[case]
        text='Annen mobil forbrenning er omtalt.';doc['pages'][0]['text']=text;doc['metadata']={}
        case.update(question='Hva sier teksten om mobil forbrenning?',status='provisional',category='single_fact',variant='base',scope_pages=[1])
        case['components']=[{'id':'technical','expected_answer':text,'qualifications':['Gjelder mobil\nforbrenning.'],
                             'evidence_requirements':[{'alternatives':[{'page':1,'start':0,'end':len(text),'quote':text}]}]}]
        before=canonical(doc)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'questions.json';path.write_bytes(canonical(key))
            _,cases,_=ev.load_questions(path,doc,identity)
            score=ev.assess(cases[0],[],'synthetic_controls')
            self.assertFalse(score['assessable']);self.assertEqual(score['exclusion'],'provisional_case')
            self.assertEqual(cases[0]['components'][0]['expected_answer'],text);self.assertEqual(canonical(doc),before)
            for target in ('extra','id','expected_answer','span_extra','page'):
                bad=copy.deepcopy(key);component=bad['cases'][0]['components'][0]
                if target=='page':doc['pages'][0]['text']=text+'\nTelefon'
                elif target=='span_extra':component['evidence_requirements'][0]['alternatives'][0]['extra']='mobil forbrenning'
                else:component[target]='mobil' if target!='extra' else 'mobil forbrenning'
                path.write_bytes(canonical(bad))
                with self.subTest(target=target),self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):ev.load_questions(path,doc,identity)
                doc['pages'][0]['text']=text

    def test_diagnostics_aggregate_only_safe_locations_categories_and_counts(self):
        doc=document('mobil forbrenning\n91234567\nsyntetisk@example.test\nTelefon Telefon')
        doc['pages'][0]['number']=12
        doc['metadata']={'/Author':'syntetisk@example.test','/secret-email@example.test':'91234567'}
        with self.assertRaises(PrivacyPatternFailure) as caught:pdf_privacy_backstop(doc)
        value=caught.exception.diagnostics;encoded=json.dumps(value)
        self.assertEqual(str(caught.exception),'privacy_pattern_flagged')
        for secret in ('91234567','syntetisk','secret-email','forbrenning','Telefon'):self.assertNotIn(secret,encoded)
        self.assertIn({'category':'contact_credit_keyword','location':'pdf_page','page':12,'count':2},value['items'])
        self.assertEqual([r['field'] for r in value['items'] if r['location']=='document_metadata'],['Author','Other'])
        with self.assertRaises(PrivacyPatternFailure) as cap:pdf_privacy_backstop(document('Telefon '*105))
        self.assertEqual(cap.exception.diagnostics['items'][0]['count'],99);self.assertTrue(cap.exception.diagnostics['truncated'])
        many=document('Telefon');many['pages']=[{**many['pages'][0],'number':i} for i in range(1,15)]
        with self.assertRaises(PrivacyPatternFailure) as cap:pdf_privacy_backstop(many)
        self.assertEqual(len(cap.exception.diagnostics['items']),12);self.assertTrue(cap.exception.diagnostics['truncated'])
        malicious={'version':1,'items':[{'category':[],'location':'pdf_page','page':1,'count':1},
            {'category':'email_pattern','location':'document_metadata','field':'secret-value','count':2,'snippet':'secret'}]}
        self.assertNotIn('secret',json.dumps(safe_diagnostics(malicious)))
