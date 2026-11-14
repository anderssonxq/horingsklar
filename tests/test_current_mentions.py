"""Original synthetic wording controls; downstream mitigation, not model evals."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from horingsklar.current_mentions import assess
from horingsklar.product_selection import packet_from_form,adapt,resolve_proposal
from horingsklar.product import ProductService,card_html
from horingsklar.product_render import markdown_card
from horingsklar.common import canonical,reference_clock
from horingsklar import v2
from test_split_product import SplitModel,FORM,CLOCK


def candidate(text,quote=None):
    quote=quote or text;offset=text.index(quote)
    return {'id':'synthetic-passage','quote':quote,'context':text,'context_start':100,
            'start':100+offset,'end':100+offset+len(quote)}


class CurrentMentions(unittest.TestCase):
    def test_other_negated_and_past_booking_wording_is_withheld(self):
        for text,reason in [('Du kan ikke bestille en individuell samtale.','explicitly_unavailable'),
            ('Bestilling av samtale er stengt.','explicitly_unavailable'),
            ('Det er ikke adgang til å avtale veiledning.','explicitly_unavailable'),
            ('Det var mulig å avtale veiledning i fjor.','historical_request_or_offer')]:
            with self.subTest(text=text):
                d=assess(candidate(text),'individual_conversations')
                self.assertEqual(d['decision'],'withhold');self.assertEqual(d['reason'],reason)

    def test_other_historical_receipt_wording_is_withheld(self):
        for text in ('Kommunen tok imot merknader til reguleringen i fjor.',
                     'Uttalelser til planen ble mottatt under den tidligere høringen.'):
            with self.subTest(text=text):self.assertEqual(assess(candidate(text),'feedback_request')['decision'],'withhold')

    def test_mixed_current_request_and_unrelated_past_tense_are_retained(self):
        for text in ('Vi mottok innspill i forrige runde og ber nå om merknader til den reviderte planen.',
                     'Vi ber om merknader til innspill vi mottok i fjor.',
                     'Vi ber om innspill til tiltak som ikke omtales særskilt.',
                     'Vi ber om innspill til tiltak som rapporten omtaler.',
                     'Frist for å komme med innspill og merknader til planforslaget er 22. januar 2027.'):
            with self.subTest(text=text):
                d=assess(candidate(text),'feedback_request');self.assertEqual(d['decision'],'retain');self.assertEqual(d['text'],text)
        mixed=assess(candidate('Vi mottok innspill i forrige runde og ber nå om merknader til den reviderte planen.'),'feedback_request')
        self.assertEqual([c['decision'] for c in mixed['clauses']],['withhold','retain'])

    def test_qualified_offers_and_unrelated_negatives_or_past_events_remain(self):
        for text in ('Hvis du ikke kan delta på møtet, kan du reservere tidspunkt for egen samtale.',
                     'Hvis du skulle være forhindret, kan du avtale en samtale.',
                     'Etter at møtet ble flyttet kan du bestille veiledning, selv om det ikke gis juridiske råd.',
                     'Det er ikke mulig å bestille parkering, men du kan bestille en samtale.'):
            with self.subTest(text=text):
                d=assess(candidate(text),'individual_conversations');self.assertEqual(d['decision'],'retain');self.assertEqual(d['text'],text)

    def test_governing_hypothesis_is_not_a_current_offer_or_request(self):
        for field,text in [('individual_conversations','Dersom forslaget vedtas, kan du avtale veiledning.'),
                           ('feedback_request','Hvis ordningen godkjennes, ber vi om innspill til planen.')]:
            with self.subTest(text=text):
                d=assess(candidate(text),field);self.assertEqual(d['decision'],'withhold');self.assertEqual(d['reason'],'hypothetical')

    def test_unsupported_or_descriptive_wording_uses_unresolved_fallback(self):
        for field,text in [('individual_conversations','Rapporten beskriver hvordan man kan bestille en samtale.'),
                           ('individual_conversations','Hvis finansieringen kommer på plass, kan du avtale en samtale.'),
                           ('individual_conversations','Det kan kanskje bli anledning til å reservere en samtale.'),
                           ('feedback_request','Vi mener at innspill til planen er viktige.')]:
            with self.subTest(text=text):self.assertEqual(assess(candidate(text),field)['decision'],'unresolved')

    def test_context_disqualifies_fragment_and_conflicting_clauses_stay_unresolved(self):
        c=candidate('Dersom ordningen godkjennes, kan du avtale veiledning.','kan du avtale veiledning')
        self.assertEqual(assess(c,'individual_conversations')['reason'],'hypothetical')
        c=candidate('Det er ikke mulig å bestille en samtale.','bestille en samtale')
        self.assertEqual(assess(c,'individual_conversations')['reason'],'explicitly_unavailable')
        d=assess(candidate('Du kan bestille en samtale, men du kan ikke bestille en samtale.'),'individual_conversations')
        self.assertEqual(d['decision'],'unresolved');self.assertEqual(d['reason'],'conflicting_clauses')

    def test_adapter_proposal_is_unchanged_and_unresolved_source_is_preserved_in_exports(self):
        text='Rapporten beskriver hvordan man kan bestille en samtale.'
        form={**FORM,'text':FORM['text']+'\n\n'+text};clock=reference_clock(CLOCK)
        packet=packet_from_form(form,clock);book=v2.ledger(packet,clock)
        selected=next(c['id'] for c in book['candidates'] if c['kind']=='passage' and c['quote']==text)
        raw={'temporal':{c['id']:{'role':'deadline','reason':None} for c in book['candidates'] if c['kind']=='date'},
             'audience':[],'event_audience':[],'case_reference':[],'subject':None,'summary_passages':[],
             'feedback_passages':[],'submission_passages':[],'conversation_passages':[selected]}
        p=adapt(canonical(raw),book);before=copy.deepcopy(p);result=resolve_proposal(book,p,clock)
        self.assertEqual(p,before);self.assertEqual(result['individual_conversations'],[])
        self.assertEqual(result['current_field_assessment']['states']['individual_conversations'],'unresolved')
        self.assertEqual(result['current_field_source_information'][0]['text'],text)
        for rendered in (card_html(packet,book,result,'ARTIFICIAL',.1),markdown_card(packet,book,result)):
            self.assertIn('Ikke avklart som et aktuelt tilbud',rendered)
            self.assertIn('Modellvalgt kildeinformasjon',rendered);self.assertIn(selected,rendered)
        self.assertEqual(result['deadline']['date']['value'],'2026-12-18')

    def test_service_saves_unchanged_model_selection_and_separate_derived_decision(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);model=SplitModel(root)
            form={**FORM,'text':FORM['text']+'\n\nVi fikk merknader til planen i fjor.\n\nDu kan ikke bestille en individuell samtale.'}
            answer=ProductService(root,model,True).analyse(form,CLOCK);out=Path(answer['directory'])
            self.assertEqual(answer['metadata']['status'],'saved');self.assertEqual(model.calls,2)
            proposal=json.loads((out/'decision.json').read_bytes());self.assertTrue(proposal['feedback_passages']);self.assertTrue(proposal['conversation_passages'])
            result=answer['result'];self.assertFalse(result['overview']['feedback_request']);self.assertFalse(result['individual_conversations'])
            self.assertEqual(len(result['current_field_source_information']),2)
            self.assertEqual(json.loads((out/'field-assessment.json').read_bytes()),result['current_field_assessment'])
            self.assertFalse(result['current_field_assessment']['model_accuracy_proven'])
            self.assertEqual(answer['metadata']['current_field_review'],'model_selections_withheld_or_unresolved')
            self.assertEqual(result['summary_status'],'model_summary');self.assertEqual(result['deadline']['date']['value'],'2026-12-18')
