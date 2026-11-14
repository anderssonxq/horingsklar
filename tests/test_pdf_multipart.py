"""Synthetic clause/coverage controls; no model calls or human gold labels."""
import copy
import unittest
from unittest.mock import patch

from scripts.check_pdf_multipart import synthetic_cases
from horingsklar.pdf_document import question_clauses,retrieve,retrieve_single,verify_quote,POLICY,select_passages
from test_pdf_retrieval import document


class PdfMultipart(unittest.TestCase):
    def test_explicit_requests_detected_without_changing_clause_words(self):
        q='Hvor ligger biblioteket, og hvilke vilkår gjelder for verkstedet?'
        self.assertEqual(question_clauses(q),['Hvor ligger biblioteket','hvilke vilkår gjelder for verkstedet?'])
        self.assertEqual(len(question_clauses('Hva bygges ved biblioteket, og hvor ligger huset, og når åpner døren?')),3)

    def test_ordinary_og_compounds_quotes_negations_conditions_are_not_split(self):
        questions=['Hva gjelder for gående og syklende?',
            'Hvor ligger inngang og utgang?',
            'Hva skjer med biblioteket, og verkstedet?',
            'Hva betyr «hvor ligger huset, og hva bygges»?',
            'Hva betyr "hvor ligger huset, og hva bygges"?',
            'Hva betyr \'hvor ligger huset, og hva bygges\'?',
            'Hva er planen (hvor ligger huset, og hva bygges)?',
            'Hva skjer hvis døren stenges, og hvor ligger utgangen?',
            'Hva skjer dersom døren stenges, og hvor ligger utgangen?',
            'Hva er ikke tillatt, og hvilke unntak gjelder?',
            'Hva er tillatt uten bestilling, og hvilke vilkår gjelder?',
            'Hva gjelder så lenge døren er åpen, og hvor ligger huset?',
            'Hva skjer med mindre døren åpnes, og hva bygges?',
            'Hva skjer selv om døren stenges, og hvor ligger utgangen?',
            'Beskriv huset, og hvor ligger utgangen?',
            'Hva bygges, og hvor?',
            'Hva bygges, og hvor ligger huset, og når åpner døren, og hvilke vilkår gjelder?']
        for q in questions:
            with self.subTest(q=q):self.assertEqual(question_clauses(q),[q])

    def test_two_synthetic_multifacet_documents_keep_both_facts_and_conditions(self):
        for name,q,doc,pages in synthetic_cases():
            with self.subTest(name=name):
                before=copy.deepcopy(doc);rows=retrieve(doc,q)
                self.assertTrue(set(pages)<={p['page'] for p in rows})
                self.assertEqual(rows[0]['id'],retrieve_single(doc,q)[0]['id'])
                for row in rows:verify_quote(doc,row)
                self.assertEqual(doc,before)

    def test_single_part_results_are_identical(self):
        doc=document(['Inngangen ligger mot nord.','Utgangen ligger mot sør.'])
        for q in ['Hvor ligger inngangen?','Hvor ligger inngang og utgang?']:
            self.assertEqual(retrieve(doc,q),retrieve_single(doc,q))

    def test_duplicate_ids_merge_and_selection_limits_remain(self):
        doc=document(['Biblioteket har inngang mot nord. Verkstedet krever bestilling.']*12)
        rows=retrieve(doc,'Hvor ligger biblioteket, og hvilke vilkår gjelder for verkstedet?')
        self.assertEqual(len(rows),len({p['id'] for p in rows}));self.assertLessEqual(len(rows),6)
        self.assertLessEqual(sum(len(p['quote']) for p in rows),7000)
        self.assertEqual(select_passages([rows[0],rows[0]]),rows[:1])

    def test_unsupported_clause_does_not_create_a_passage_or_answer(self):
        doc=document(['Biblioteket ligger mot nord.'])
        rows=retrieve(doc,'Hvor ligger biblioteket, og hvilke kostnader budsjetteres?')
        self.assertEqual([p['quote'] for p in rows],['Biblioteket ligger mot nord.'])
        self.assertEqual(retrieve(doc,'Hvilke kostnader budsjetteres?'),[])

    def test_repeatable_three_clause_selection_preserves_global_best(self):
        doc=document(['Biblioteket ligger mot nord.','Verkstedet krever bestilling.','Kafeen åpner klokken ti.'])
        q='Hvor ligger biblioteket, og hvilke vilkår har verkstedet, og når åpner kafeen?'
        a=retrieve(doc,q);self.assertEqual(a,retrieve(doc,q));self.assertEqual({p['page'] for p in a},{1,2,3})
        self.assertEqual(a[0]['id'],retrieve_single(doc,q)[0]['id'])

    def test_character_budget_is_shared_across_clauses(self):
        doc=document(['Biblioteket ligger mot nord.','Verkstedet krever bestilling.'])
        with patch.dict(POLICY,{'max_context_chars':30}):
            rows=retrieve(doc,'Hvor ligger biblioteket, og hvilke vilkår gjelder for verkstedet?')
            self.assertLessEqual(sum(len(p['quote']) for p in rows),30)


if __name__=='__main__':unittest.main()
