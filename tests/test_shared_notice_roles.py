"""Original synthetic display controls; distinct structured roles stay intact."""
import copy
import unicodedata
import unittest
from horingsklar import v2
from horingsklar.common import canonical,reference_clock
from horingsklar.presentation import html_card,markdown_card,shared_audience_feedback,SHARED_AUDIENCE_FEEDBACK
from horingsklar.product_selection import packet_from_form,selection_evidence,adapt,resolve_proposal
import test_split_product


class SharedNoticeRoles(unittest.TestCase):
    def setUp(self):
        self.clock=reference_clock('2026-11-28T12:00:00+01:00')
        text=(test_split_product.FORM['text']+'\n\nVi ber kommuner og lag om innspill til åpningstidene.'
              '\n\nFolkemøtet er åpent for alle interesserte.')
        self.packet=packet_from_form({**test_split_product.FORM,'text':text},self.clock)
        self.book=v2.ledger(self.packet,self.clock);eligible=selection_evidence(self.book)
        ident=next(i for i in eligible['feedback'] if i in eligible['audience'])
        proposal=test_split_product.SplitProduct.empty_selection(self.book)
        proposal.update(audience=[ident],feedback_passages=[ident],event_audience=eligible['event_audience'][:1])
        self.result=resolve_proposal(self.book,adapt(canonical(proposal),self.book),self.clock)

    def render(self,result):
        return (html_card(self.packet,self.book,result,'Synthetic fixture',0,self.clock),
                markdown_card(self.packet,self.book,result,clock=self.clock))

    def test_current_supported_shared_quote_groups_without_mutating_json_or_source_uses(self):
        before=canonical(self.result)
        self.assertTrue(shared_audience_feedback(self.result))
        for output in self.render(self.result):
            self.assertIn(SHARED_AUDIENCE_FEEDBACK,output)
            self.assertNotIn('Hvem inviteres til å svare?',output)
            self.assertNotIn('Hva bes det om innspill til?',output)
            self.assertIn('Møtedeltakere',output);self.assertIn('alle interesserte',output)
            self.assertIn('Aktuell forespørsel om innspill',output)
            self.assertIn('Hvem inviteres til å svare',output)  # Both source-use labels remain.
            self.assertIn('Sjekk før du bruker oversikten',output)
        self.assertEqual(before,canonical(self.result))

    def test_only_nfc_and_whitespace_are_normalized(self):
        r=copy.deepcopy(self.result)
        r['overview']['feedback_request'][0]['text']=unicodedata.normalize('NFD',r['audience']['value']).replace(' ', '\n  ')
        self.assertTrue(shared_audience_feedback(r))
        for change in (lambda s:s.lower(),lambda s:s+' Ikke alle.',lambda s:s.rstrip('.')+'!',lambda s:s+' 2'):
            altered=copy.deepcopy(self.result);altered['overview']['feedback_request'][0]['text']=change(altered['audience']['value'])
            self.assertFalse(shared_audience_feedback(altered))

    def test_different_support_states_ids_qualifications_or_multiple_rows_stay_separate(self):
        variants=[]
        def variant():
            value=copy.deepcopy(self.result);variants.append(value);return value
        variant()['audience']['state']='needs_review'
        variant()['audience']['value']=''
        variant()['overview']['feedback_request'].append(copy.deepcopy(self.result['overview']['feedback_request'][0]))
        variant()['overview']['feedback_request'][0]['evidence']=[]
        variant()['audience']['evidence']=self.result['event_audience'][0]['evidence'].split()
        variant()['overview']['feedback_request'][0]['text']+=' unntatt biblioteklag'
        variant().pop('current_field_assessment')  # Historical results without current assessment.
        for state in ('unresolved','not_extracted','conflicting'):
            variant()['current_field_assessment']['states']['feedback_request']=state
        for decision in ('withhold','unresolved'):
            r=variant();r['current_field_assessment']['decisions'].append({'field':'feedback_request','decision':decision})
        r=variant();r['current_field_source_information']=[{'field':'feedback_request','text':'Tidligere innspill',
            'reason':'historical_receipt','decision':'withhold','evidence':r['audience']['evidence']}]
        for r in variants:
            with self.subTest(result=r):
                self.assertFalse(shared_audience_feedback(r))
                for output in self.render(r):
                    self.assertNotIn(SHARED_AUDIENCE_FEEDBACK,output)
                    self.assertIn('Hva bes det om innspill til?',output)
                    if r['audience']['value']:self.assertIn('Hvem inviteres til å svare?',output)
