"""Synthetic answer controls; no real PDF, human gold or model calls."""
import copy
import json
import unittest

from horingsklar.pdf_answer import deduplicate_points,resolve
from horingsklar.pdf_document import passages
from horingsklar.common import sha,Failure


class PdfAnswerDuplicates(unittest.TestCase):
    def setUp(self):
        self.doc={'id':'synthetic','sha256':sha(b'synthetic duplicate controls'),'pages':[
            {'number':i,'printed_label':str(i),'text':text,'readable':True}
            for i,text in enumerate(['Et leserom foreslås.','Et leserom foreslås.','Et verksted beholdes.'],1)]}
        self.rows=passages(self.doc)

    def point(self,text,index=0):return {'text':text,'evidence':[self.rows[index]['id']]}

    def resolved(self,points):return resolve(json.dumps({'points':points},ensure_ascii=False).encode(),self.doc,self.rows)

    def test_exact_duplicates_merge_all_citations_and_keep_first_wording(self):
        points=[self.point('Et leserom foreslås.'),self.point('Et leserom foreslås.',1),self.point('Et leserom foreslås.',2)]
        result=self.resolved(points)
        self.assertEqual(len(result['points']),1)
        self.assertEqual(result['points'][0]['evidence'],[p['id'] for p in self.rows])
        self.assertEqual(len(result['citations']),3)
        self.assertEqual(result['original_points'],points)
        self.assertEqual(result['point_normalization']['removed_duplicates'],[
            {'original_index':1,'retained_original_index':0},{'original_index':2,'retained_original_index':0}])

    def test_normalizes_only_whitespace_and_unicode_composition(self):
        first=self.point('Et blått rom.');second=self.point('Et  bla\u030att\nrom.')
        result=self.resolved([first,second]);self.assertEqual(result['points'],[first])
        self.assertEqual(result['original_points'],[first,second])

    def test_distinct_fact_substring_condition_negation_number_and_punctuation_survive(self):
        pairs=[('Et leserom foreslås.','Et verksted beholdes.'),
               ('Bredde 6 m','Utbedring av kurvatur og bredde 6 m'),
               ('Adgang tillatt.','Adgang tillatt dersom døren er åpen.'),
               ('Adgang tillatt.','Adgang ikke tillatt.'),
               ('Bredde 6 m.','Bredde 8 m.'),('Tillatt?','Tillatt.'),
               ('Rom A beholdes.','Rom a beholdes.')]
        for a,b in pairs:
            with self.subTest(a=a,b=b):self.assertEqual(len(self.resolved([self.point(a),self.point(b)])['points']),2)

    def test_same_citation_does_not_make_distinct_points_duplicates(self):
        points=[self.point('Et leserom foreslås.'),self.point('Et verksted beholdes.'),self.point('Bestilling kreves.')]
        self.assertEqual(self.resolved(points)['points'],points)

    def test_duplicate_validation_cannot_be_bypassed(self):
        bad=self.point('Et leserom foreslås.');bad['evidence']=['unknown']
        with self.assertRaisesRegex(Failure,'pdf_answer_citation'):self.resolved([self.point(bad['text']),bad])
        bad=self.point('Et leserom foreslås.');bad['evidence']*=2
        with self.assertRaisesRegex(Failure,'pdf_answer_citation'):self.resolved([self.point(bad['text']),bad])

    def test_empty_answer_and_input_immutability(self):
        result=self.resolved([]);self.assertTrue(result['insufficient_support']);self.assertEqual(result['original_points'],[])
        points=[self.point('Et leserom foreslås.'),self.point('Et leserom foreslås.',1)]
        before=copy.deepcopy(points);deduplicate_points(points);self.assertEqual(points,before)


if __name__=='__main__':unittest.main()
