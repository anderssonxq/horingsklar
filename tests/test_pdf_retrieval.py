"""Agent-authored synthetic retrieval controls; no human gold or inference."""
import copy
import unittest

from horingsklar.common import sha
from horingsklar.pdf_document import passages,retrieve,retrieval_tokens,condition_weight,verify_quote,POLICY


def document(texts):
    doc={'sha256':sha(b'synthetic retrieval controls'),'pages':[
        {'number':i,'printed_label':str(i),'text':text,'readable':True} for i,text in enumerate(texts,1)]}
    doc['passages']=passages(doc)
    return doc


class PdfRetrieval(unittest.TestCase):
    def test_narrow_compound_equivalence_not_arbitrary_splitting(self):
        self.assertEqual(retrieval_tokens('vegbredde bredde'),['bredde','bredde'])
        self.assertEqual(retrieval_tokens('breddeutvidelse veibredde'),['breddeutvidelse','veibredde'])

    def test_planned_and_existing_width_with_different_values_and_no_place_names(self):
        doc=document(['Eksisterende situasjon\nVegen har vegbredde 4 m.',
                      'Prosjektet har økt bredde til 6 m.'])
        self.assertEqual(retrieve(doc,'Hvilken vegbredde er planlagt?')[0]['page'],2)
        weighted=next(p for p in retrieve(doc,'Hvilken vegbredde er planlagt?') if p['page']==1)
        self.assertEqual(weighted['condition_weight'],.8)
        self.assertAlmostEqual(weighted['retrieval_score'],weighted['bm25_score']*.8,delta=.000001)
        self.assertEqual(retrieve(doc,'Hva er eksisterende vegbredde?')[0]['page'],1)
        self.assertIn(1,[p['page'] for p in retrieve(doc,'Hva er dagens vegbredde?')])

    def test_heading_preference_is_soft_and_explicit(self):
        self.assertEqual(condition_weight('Foreslått bredde?','Eksisterende situasjon\nBredde 4 m.'),.8)
        for question in ['Bredde?','Dagens bredde?','Planlagt eller eksisterende bredde?']:
            self.assertEqual(condition_weight(question,'Eksisterende situasjon\nBredde 4 m.'),1.)
        self.assertEqual(condition_weight('Planlagt bredde?','Eksisterende situasjon\nBredde 4 m.\nVirkninger av reguleringsplanen\nBredde 6 m.'),1.)
        self.assertEqual(condition_weight('Planlagt bredde?','Teksten nevner eksisterende situasjon i en setning.'),1.)

    def test_other_topics_keep_existing_and_proposed_evidence(self):
        doc=document(['Eksisterende situasjon\nBussholdeplass har leskur.',
                      'Virkninger av reguleringsplanen\nBussholdeplass får nytt leskur.',
                      'Gangvegen beholdes sammenhengende for gående og syklende.'])
        self.assertEqual(retrieve(doc,'Eksisterende bussholdeplass?')[0]['page'],1)
        self.assertEqual(retrieve(doc,'Gangvegen for gående og syklende?')[0]['page'],3)

    def test_saved_index_is_not_rewritten_and_stale_terms_are_not_used(self):
        doc=document(['Prosjektet har økt bredde til 6 m.'])
        doc['passages'][0]['retrieval_text']='unrelated legacy index'
        before=copy.deepcopy(doc);rows=retrieve(doc,'Planlagt vegbredde?')
        self.assertTrue(rows);self.assertEqual(doc,before)
        self.assertEqual(verify_quote(doc,rows[0])['quote'],doc['pages'][0]['text'])

    def test_unsupported_terms_do_not_create_evidence(self):
        doc=document(['Gangvegen beholdes. Prosjektet har økt bredde til 6 m.'])
        self.assertEqual(retrieve(doc,'Kostnad kroner?'),[])
        rows=retrieve(doc,'Prosjektet kostnad kroner?')
        # Shared generic words can retrieve context, never an invented answer.
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]['quote'],doc['pages'][0]['text'])
        self.assertNotIn('kroner',rows[0]['quote'])

    def test_policy_limits_and_exact_binding(self):
        doc=document(['Bredde '+('veg '*250)+str(i) for i in range(12)])
        rows=retrieve(doc,'Planlagt vegbredde?')
        self.assertLessEqual(len(rows),6)
        self.assertLessEqual(sum(len(p['quote']) for p in rows),7000)
        self.assertEqual(POLICY['max_passages'],6);self.assertEqual(POLICY['max_context_chars'],7000)
        for row in rows:verify_quote(doc,row)

    def test_repeatable_ties(self):
        doc=document(['Lik bredde.','Lik bredde.'])
        self.assertEqual([p['page'] for p in retrieve(doc,'Bredde?')],[1,2])


if __name__=='__main__':unittest.main()
