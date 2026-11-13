"""Admission controls for verified generated IDs; no model calls or human attestations."""
import copy
from pathlib import Path
import unittest

from horingsklar.admission import admit,privacy_backstop
from horingsklar.common import Failure,read_json,reference_clock,text_hash
from horingsklar.product_contract import packet_from_form

ROOT=Path(__file__).parents[1]
CLOCK=reference_clock('2026-11-13T14:00:00+01:00')
# Original synthetic issue #2 reproducer. Deliberately no final newline.
HARMLESS_TEXT=('SYNTHETIC – egen utviklingstekst.\n'
               'Høring om bibliotekplan. Eksempel 7.\n'
               'Høringsfrist: 9. desember 2026.')


class GeneratedIdentifierPrivacy(unittest.TestCase):
    def form(self):
        return {'text':HARMLESS_TEXT,'title':'Eget syntetisk eksempel',
                'kind':'SYNTHETIC','synthetic_confirm':True,'mode':'baseline'}

    def packet(self):return packet_from_form(self.form(),CLOCK)

    def test_exact_harmless_reproducer_passes_the_normal_form_and_admission_route(self):
        packet=self.packet();before=copy.deepcopy(packet)
        self.assertEqual(packet['packet_id'],'notice_ef90795482e8c93d')
        self.assertIn('90795482',packet['packet_id'])
        self.assertEqual(packet['sources'][0]['text'],HARMLESS_TEXT)
        self.assertEqual(packet['sources'][0]['text_sha256'],text_hash(HARMLESS_TEXT))
        self.assertEqual(admit(packet,CLOCK),before)
        self.assertEqual(packet,before)
        # The generic helper has no verified-source context of its own.
        with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):privacy_backstop(packet)

    def test_a_matching_shape_or_another_sources_id_does_not_get_the_exception(self):
        packet=self.packet()
        for forged in ('notice_12345678abcdef00','custom_12345678','notice_ef90795482e8c93e'):
            changed=copy.deepcopy(packet);changed['packet_id']=forged
            with self.subTest(forged=forged),self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                admit(changed,CLOCK)
        changed=copy.deepcopy(packet);changed['sources'][0]['text']+='\nAnnen syntetisk tekst.'
        changed['sources'][0]['text_sha256']=text_hash(changed['sources'][0]['text'])
        with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):admit(changed,CLOCK)
        changed=copy.deepcopy(packet);changed['packet_id']='custom_safe_id'
        self.assertEqual(admit(changed,CLOCK)['packet_id'],'custom_safe_id')

    def test_the_source_hash_must_be_valid_before_the_generated_id_is_trusted(self):
        packet=self.packet();packet['sources'][0]['text_sha256']='ef90795482e8c93d'+'0'*48
        with self.assertRaisesRegex(Failure,'source_hash_mismatch'):admit(packet,CLOCK)
        packet['packet_id']='notice_12345678abcdef00'
        packet['sources'][0]['text_sha256']='12345678abcdef00'+'0'*48
        with self.assertRaisesRegex(Failure,'source_hash_mismatch'):admit(packet,CLOCK)

    def test_flagged_source_content_and_title_still_fail_with_a_verified_generated_id(self):
        for flagged in ('12345678','test@example.invalid','Telefon: ikke oppgitt'):
            with self.subTest(flagged=flagged):
                with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                    packet_from_form({**self.form(),'text':HARMLESS_TEXT+'\n'+flagged},CLOCK)
                with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                    packet_from_form({**self.form(),'title':flagged},CLOCK)

    def test_the_same_value_is_still_checked_in_user_controlled_fields(self):
        packet=self.packet();marker=packet['packet_id']
        for field in ('locator','publisher','source_id'):
            changed=copy.deepcopy(packet);changed['sources'][0][field]=marker
            with self.subTest(field=field),self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                admit(changed,CLOCK)
        with self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
            privacy_backstop({'packet_id':marker,'nested':{'packet_id':marker}},generated_packet_id=marker)

    def test_urls_and_pending_review_descriptions_keep_the_existing_guard(self):
        # Existing artificial pending-review fixture; no positive human review is invented.
        packet=read_json(ROOT/'fixtures/real_review_pending.json')
        packet['packet_id']='notice_'+text_hash(packet['sources'][0]['text'])[:16]
        for field in ('url','publisher','locator'):
            changed=copy.deepcopy(packet)
            changed['sources'][0][field]='https://example.invalid/12345678' if field=='url' else 'test@example.invalid'
            with self.subTest(field=field),self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                admit(changed,CLOCK)
        for field,value in [('rights_basis','test@example.invalid'),('terms_url','https://example.invalid/12345678')]:
            changed=copy.deepcopy(packet);changed['sources'][0]['review'][field]=value
            with self.subTest(field=field),self.assertRaisesRegex(Failure,'privacy_pattern_flagged'):
                admit(changed,CLOCK)
        with self.assertRaisesRegex(Failure,'human_review_incomplete'):admit(packet,CLOCK)
