"""Original synthetic controls for two-stage product behavior; no live inference."""
import json
from pathlib import Path
import tempfile
import unittest
from horingsklar.common import canonical,reference_clock,Failure
from horingsklar.product import ProductService,card_html
from horingsklar.product_budget import DevelopmentAllowance,CurrentDevelopmentJournal
from horingsklar.product_selection import output_schema,messages,summary_messages,adapt,packet_from_form,selection_evidence,resolve_proposal,attach_summary
from horingsklar.product_render import markdown_card
from horingsklar import v2
from test_product import FakeModel

FORM={'kind':'SYNTHETIC','synthetic_confirm':True,'mode':'model','title':'Original syntetisk bibliotekhøring',
      'text':'SYNTHETIC – original utviklingstekst.\n\nPlanen foreslår lengre åpningstid for bedre tilgang til biblioteket.\n\nSvarfrist: 18. desember 2026.'}
CLOCK='2026-11-14T10:00:00+01:00'

class SplitModel(FakeModel):
    def __init__(self,root):super().__init__(root);self.summary_bad=False;self.chats=[]
    def prepare(self,chat,schema,stop,out):self.chats.append(chat);return super().prepare(chat,schema,stop,out)
    def complete(self,request,out):
        if 'sentences' in self.schema['properties']:
            self.calls+=1
            value={'sentences':[] if self.summary_bad else ['Planen gir bedre tilgang gjennom lengre åpningstid.']}
            return {'content':json.dumps(value),'tokens_predicted':2,'tokens_evaluated':3,'tokens':[1,2],
                'tokens_cached':4,'timings':{'cache_n':0,'prompt_n':3,'predicted_n':2},'stop':True,'stop_type':'eos',
                'truncated':False,'id_slot':0,'generation_settings':{'seed':42,'n_predict':2048,'temperature':.2,'samplers':['temperature']}}
        response=super().complete(request,out);value=json.loads(response['content'])
        data=json.loads(self.messages[1]['content'])
        ident=next(c['id'] for c in data['candidates'] if c['kind']=='passage' and c['quote'].startswith('Planen'))
        value['summary_passages']=[ident]
        # These positive-control choices are explicit simulated selections;
        # schema minimums must never make them mandatory.
        for key in ('feedback_passages','conversation_passages'):
            value[key]=self.schema['properties'][key]['items'].get('enum',[])[:1]
        for row in value['temporal'].values():row['role']='deadline'
        response['content']=json.dumps(value);return response

class SplitProduct(unittest.TestCase):
    @staticmethod
    def empty_selection(book):
        return {'temporal':{c['id']:{'role':'unresolved','reason':None} for c in book['candidates'] if c['kind']=='date'},
                'audience':[],'event_audience':[],'case_reference':[],'subject':None,
                'summary_passages':[],'feedback_passages':[],'submission_passages':[],'conversation_passages':[]}

    def test_keyword_candidates_allow_empty_selections_through_actual_adapter(self):
        controls=[('conversation_passages','conversation','Det er ikke mulig å reservere tidspunkt for egen samtale.'),
                  ('feedback_passages','feedback','Vi mottok innspill til planforslaget i forrige runde.'),
                  ('conversation_passages','conversation','Hvis ordningen vedtas, vil det bli mulig å reservere tidspunkt for egen samtale.'),
                  ('feedback_passages','feedback','Dersom planen blir sendt på høring, vil vi be om innspill til tiltakene.'),
                  ('conversation_passages','conversation','Rapporten beskriver hvordan man kunne reservere tidspunkt for egen samtale i fjor.'),
                  ('summary_passages','summary','Det gamle forslaget er omtalt som et eksempel, ikke som et nytt forslag.')]
        clock=reference_clock(CLOCK)
        for field,key,text in controls:
            with self.subTest(text=text):
                packet=packet_from_form({**FORM,'text':'SYNTHETIC – original utviklingstekst.\n\n'+text},clock)
                book=v2.ledger(packet,clock);self.assertTrue(selection_evidence(book)[key])
                spec=output_schema(book)['properties'][field]
                self.assertEqual(spec['minItems'],0);self.assertGreater(spec['maxItems'],0)
                p=adapt(canonical(self.empty_selection(book)),book)
                self.assertEqual(p[field],[])
                result=resolve_proposal(book,p,clock)
                self.assertEqual(result['individual_conversations'],[])
                self.assertEqual(result['overview']['feedback_request'],[])
                self.assertEqual(result['summary_sources'],[])

    def test_positive_requests_and_offers_keep_unrelated_negative_qualifications(self):
        controls=[('feedback_passages','Frist for å komme med innspill og merknader til planforslaget er 18. desember 2026.'),
                  ('feedback_passages','Vi ber om innspill til planforslaget, også om tiltak som ikke omtales særskilt.'),
                  ('conversation_passages','Berørte leietakere kan reservere tidspunkt for egen samtale.'),
                  ('conversation_passages','Hvis du ikke kan delta på møtet, kan du reservere tidspunkt for egen samtale.'),
                  ('conversation_passages','Berørte leietakere kan reservere tidspunkt for egen samtale, men det er ikke nødvendig å bestille gruppemøtet.')]
        clock=reference_clock(CLOCK)
        for field,text in controls:
            with self.subTest(text=text):
                packet=packet_from_form({**FORM,'text':'SYNTHETIC – original utviklingstekst.\n\n'+text},clock)
                book=v2.ledger(packet,clock);candidate=next(c for c in book['candidates'] if c['kind']=='passage' and c['quote']==text)
                payload=self.empty_selection(book);payload[field]=[candidate['id']]
                p=adapt(canonical(payload),book);result=resolve_proposal(book,p,clock)
                rows=result['overview']['feedback_request'] if field=='feedback_passages' else result['individual_conversations']
                self.assertEqual(rows[0]['text'],text);self.assertEqual(rows[0]['evidence'],[candidate['id']])
                self.assertEqual(packet['sources'][0]['text'][candidate['start']:candidate['end']],text)
                for rendered in (card_html(packet,book,result,'ARTIFICIAL',.1),markdown_card(packet,book,result)):
                    self.assertIn(candidate['id'],rendered);self.assertNotIn('Bestilles særskilt',rendered)

    def test_negative_selected_quote_never_gains_affirmative_booking_guidance(self):
        text='Det er ikke mulig å reservere tidspunkt for egen samtale.';clock=reference_clock(CLOCK)
        packet=packet_from_form({**FORM,'text':'SYNTHETIC – original utviklingstekst.\n\n'+text},clock);book=v2.ledger(packet,clock)
        payload=self.empty_selection(book);payload['conversation_passages']=selection_evidence(book)['conversation'][:1]
        result=resolve_proposal(book,adapt(canonical(payload),book),clock)
        for rendered in (card_html(packet,book,result,'ARTIFICIAL',.1),markdown_card(packet,book,result)):
            self.assertIn('Det er ikke mulig å reservere',rendered)
            self.assertIn('Ikke brukt som aktuelt tilbud',rendered)
            self.assertIn('Sitatet sier at bestilling ikke er mulig.',rendered)
            self.assertIn('Individuelle samtaler · Ikke brukt som aktuelt tilbud',rendered)
            self.assertNotIn('Bestilles særskilt',rendered)

    def test_abstention_saves_card_without_dispatching_summary_and_prompt_explains_support(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);model=FakeModel(root)
            form={**FORM,'text':FORM['text']+'\n\nDet er ikke mulig å reservere tidspunkt for egen samtale.\n\nVi mottok innspill til planforslaget i forrige runde.'}
            answer=ProductService(root,model,True).analyse(form,CLOCK)
            self.assertEqual(answer['metadata']['status'],'saved');self.assertEqual(model.calls,1)
            self.assertEqual(answer['result']['individual_conversations'],[])
            self.assertEqual(answer['result']['overview']['feedback_request'],[])
            self.assertEqual(answer['result']['summary_sources'],[])
            self.assertNotIn('Bestilles særskilt',answer['card_html'])
            self.assertNotIn('## Individuelle samtaler',(Path(answer['directory'])/'card.md').read_text(encoding='utf-8'))
            system=model.messages[0]['content']
            for phrase in ('not proof','CURRENT','historical','negated','hypothetical/conditional','descriptive','qualifications','"ikke"'):
                self.assertIn(phrase,system)

    def test_policy_successor_preserves_old_header_attempts_and_records_both_stages(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);old=DevelopmentAllowance(root)
            for i in range(20):old.reserve('historical-'+str(i))
            before={p:p.read_bytes() for p in old.directory.iterdir() if p.is_file()}
            journal=CurrentDevelopmentJournal(root);a=journal.intent('new-run','facts');journal.event(a,'completed');journal.event(a,'accepted')
            b=journal.intent('new-run','summary');journal.event(b,'unknown','request_timeout')
            self.assertEqual(journal.used(),22);self.assertEqual(old.used(),20)
            self.assertTrue(all(p.read_bytes()==raw for p,raw in before.items()))
            with self.assertRaises(FileExistsError):journal.event(a,'accepted')
            self.assertFalse((root/'task-state/task001').exists())

    def test_two_requests_only_selected_text_supplied_and_code_attaches_actual_basis(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);model=SplitModel(root);answer=ProductService(root,model,True).analyse(FORM,CLOCK)
            self.assertEqual(answer['metadata']['status'],'saved');self.assertEqual(model.calls,2)
            self.assertEqual(answer['metadata']['requests_sent'],2);self.assertEqual(answer['metadata']['requests_completed'],2)
            self.assertEqual(answer['result']['model_calls'],2);self.assertEqual(answer['result']['summary_status'],'model_summary')
            supplied=json.loads(model.chats[1][1]['content'])['utdrag']
            self.assertEqual(supplied,['Planen foreslår lengre åpningstid for bedre tilgang til biblioteket.'])
            self.assertNotIn('18. desember',str(model.chats[1]));self.assertNotIn('ev-',str(model.chats[1]))
            row=answer['result']['overview']['summary'][0];self.assertEqual(row['basis'],'\n\n'.join(supplied))
            self.assertEqual(answer['result']['deadline']['date']['value'],'2026-12-18')
            self.assertEqual(CurrentDevelopmentJournal(root).used(),2)

    def test_failed_summary_keeps_facts_and_labels_excerpt_in_both_exports(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);model=SplitModel(root);model.summary_bad=True
            answer=ProductService(root,model,True).analyse(FORM,CLOCK)
            self.assertEqual(answer['metadata']['status'],'saved');self.assertEqual(model.calls,2)
            self.assertEqual(answer['result']['summary_status'],'source_excerpt')
            self.assertEqual(answer['result']['deadline']['date']['value'],'2026-12-18')
            self.assertEqual(answer['result']['summary_failure_code'],'summary_response_shape')
            self.assertIn('Kildeutdrag – modellomtale kunne ikke lages',answer['card_html'])
            out=Path(answer['directory']);self.assertTrue((out/'summary/stage-failure.json').exists())
            self.assertEqual(answer['metadata']['stages'][1]['status'],'failed')
            self.assertIn('Kildeutdrag – modellomtale kunne ikke lages',(out/'card.md').read_text(encoding='utf-8'))

    def test_selection_schema_and_adapter_reject_heading_and_duplicate_passages(self):
        packet=packet_from_form(FORM,reference_clock(CLOCK));book=v2.ledger(packet,reference_clock(CLOCK))
        model=SplitModel(Path('.'));model.schema=output_schema(book);model.messages=messages(packet,book,model.schema)
        p=json.loads(model.complete({},Path('.'))['content']);p['summary_passages']*=2
        with self.assertRaisesRegex(Failure,'product_passage_selection'):adapt(canonical(p),book)

    def test_general_request_bookable_conversations_and_secondary_limitations_are_separate(self):
        form={**FORM,'text':FORM['text']+'\n\nFrist for å komme med innspill til planforslaget er 18. desember 2026.\n\n'
            'Berørte leietakere kan reservere tidspunkt for egen samtale.\n\n'
            'Møtet er åpent for alle interesserte.\n\nVi vil ikke kunne besvare spørsmål om prisnivå før vedtaket.'}
        clock=reference_clock(CLOCK);packet=packet_from_form(form,clock);book=v2.ledger(packet,clock);eligible=selection_evidence(book)
        quotes={c['id']:c['quote'] for c in book['candidates']}
        self.assertTrue(any('planforslaget' in quotes[i] for i in eligible['feedback']))
        self.assertTrue(eligible['conversation']);self.assertFalse(set(eligible['conversation'])&set(eligible['event_audience']))
        self.assertTrue(all('prisnivå' not in quotes[i] and 'reservere' not in quotes[i] for i in eligible['summary']))
        model=SplitModel(Path('.'));model.schema=output_schema(book);model.messages=messages(packet,book,model.schema)
        p=adapt(canonical(json.loads(model.complete({},Path('.'))['content'])),book);result=resolve_proposal(book,p,clock)
        self.assertTrue(result['individual_conversations']);self.assertTrue(result['secondary_information'])
        original=list(result['deadline']['evidence']);self.assertGreater(len(original),1)
        html=card_html(packet,book,result,'ARTIFICIAL',.1);md=markdown_card(packet,book,result)
        for rendered in (html,md):
            self.assertIn('Individuelle samtaler',rendered);self.assertIn('Kilder og utdrag',rendered)
            self.assertIn('Flere kildepassasjer',rendered);self.assertIn('18. desember 2026',rendered.replace('\\.','.'))
            self.assertTrue(all(i in rendered for i in original))
        self.assertEqual(result['deadline']['date']['value'],'2026-12-18')
        self.assertEqual(result['deadline']['evidence'],original)

    def test_summary_unknown_send_retains_facts_and_append_only_unknown_record(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);model=SplitModel(root);original=model.complete
            def complete(request,out):
                if 'sentences' in model.schema['properties']:
                    model.calls+=1;raise Failure('request_timeout')
                return original(request,out)
            model.complete=complete;answer=ProductService(root,model,True).analyse(FORM,CLOCK)
            self.assertEqual(answer['metadata']['status'],'saved');self.assertEqual(model.calls,2)
            self.assertIsNone(answer['metadata']['requests_sent']);self.assertEqual(answer['metadata']['requests_completed'],1)
            self.assertTrue(list((root/'task-state/prototype-development/policy-v2').glob('*.unknown.json')))
            self.assertEqual(answer['result']['summary_status'],'source_excerpt')

    def test_supported_deadline_repetition_is_only_an_editorial_omission(self):
        clock=reference_clock(CLOCK);packet=packet_from_form(FORM,clock);book=v2.ledger(packet,clock)
        model=SplitModel(Path('.'));model.schema=output_schema(book);model.messages=messages(packet,book,model.schema)
        p=adapt(canonical(json.loads(model.complete({},Path('.'))['content'])),book);result=resolve_proposal(book,p,clock)
        sentences=['Planen gir lengre åpningstid.','Fristen er 18. desember 2026.']
        attach_summary(canonical({'sentences':sentences}),book,result)
        self.assertEqual(result['summary_status'],'model_summary');self.assertEqual(len(result['overview']['summary']),1)
        self.assertEqual(result['summary_generated_sentences'],sentences)
        self.assertEqual(result['summary_editorial_omissions'][0]['reason'],'supported_deadline_repetition_editorial')
        self.assertNotIn('overview_review',result)

    def test_cancellation_before_summary_dispatch_does_not_send_a_second_request(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);model=SplitModel(root);original=model.prepare
            def prepare(chat,schema,stop,out):
                if 'sentences' in schema['properties']:stop.event.set()
                return original(chat,schema,stop,out)
            model.prepare=prepare;answer=ProductService(root,model,True).analyse(FORM,CLOCK)
            self.assertEqual(answer['metadata']['status'],'cancelled');self.assertIsNone(answer['card_html'])
            self.assertEqual(model.calls,1);self.assertEqual(CurrentDevelopmentJournal(root).used(),1)
