"""New exports of recorded Qwen3 results, with no inference or historical edits."""
import copy
import json
from pathlib import Path
import re
import unittest

from horingsklar import v2
from horingsklar.common import reference_clock
from horingsklar.product_render import markdown_card
from horingsklar.render import safe

ROOT=Path(__file__).parents[1]


class ProductExport(unittest.TestCase):
    def sample(self,name):
        folder=ROOT/'evidence/product'/name
        packet=json.loads((folder/'packet.json').read_bytes());result=json.loads((folder/'result.json').read_bytes())
        return folder,packet,v2.ledger(packet,reference_clock(result['reference_clock'])),result

    def test_recorded_results_export_standalone_with_exact_quotes(self):
        for name in ('library','transport','uncertain','unknown-subject'):
            with self.subTest(name=name):
                folder,packet,book,result=self.sample(name)
                before={p.name:p.read_bytes() for p in folder.iterdir()}
                exported=markdown_card(packet,book,result)
                self.assertEqual(before,{p.name:p.read_bytes() for p in folder.iterdir()})
                self.assertNotIn('needs_review',exported);self.assertNotIn('missing_year',exported)
                self.assertNotIn('Uavklarte datoer: 0',exported)
                self.assertNotRegex(exported,r'\]\((?:ledger|metadata|packet|decision|result)\.json\)')
                byid={c['id']:c for c in book['candidates']}
                references=re.findall(r'\[\d+\]\(#([^)]*)\)',exported);self.assertTrue(references)
                for ident in references:
                    self.assertIn(f'<a id="{ident}"></a>',exported)
                    for line in byid[ident]['quote'].splitlines():self.assertIn('> '+safe(line),exported)
                self.assertEqual(exported.count('Utkast – kontroller opplysningene mot kilden før bruk.'),1)
                if name=='uncertain':
                    self.assertIn('År mangler i teksten',exported);self.assertIn('Klokkeslett ikke oppgitt',exported)
                if name=='unknown-subject':
                    self.assertIn('Ingen støttet emnekategori valgt',exported)
                    self.assertNotIn('Kilden har ikke',exported)

    def test_quote_and_wider_context_are_separate_and_source_is_escaped(self):
        _,packet,book,result=self.sample('library')
        exported=markdown_card(packet,book,result)
        deadline=next(c for c in book['candidates'] if c['id'] in result['deadline']['evidence'])
        section=exported.split(f'<a id="{deadline["id"]}"></a>',1)[1].split('<a id=',1)[0]
        quote=section.split('**Eksakt støttesitat:**',1)[1].split('<details>',1)[0]
        self.assertIn(safe(deadline['quote']),quote);self.assertNotIn('Saksnummer',quote)
        first_line=packet['sources'][0]['text'].splitlines()[0]
        self.assertIn(first_line,exported)
        altered=copy.deepcopy(book)
        next(c for c in altered['candidates'] if c['id']==deadline['id'])['quote']='<script>alert(1)</script>'
        self.assertNotIn('<script>',markdown_card(packet,altered,result))
