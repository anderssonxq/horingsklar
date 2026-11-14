"""Original synthetic display/calendar checks; never live inference."""
import copy
from datetime import datetime,timezone
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import patch,Mock
import urllib.request
import urllib.error
from horingsklar import v2
from horingsklar.common import canonical,reference_clock,Failure
from horingsklar.product_contract import packet_from_form
from horingsklar.product import ProductService,card_html
from horingsklar.product_render import markdown_card
from horingsklar.presentation import view,source_ids,source_uses,fragment_context,SUBMISSION_MISSING,field_notes
from horingsklar.presentation_time import display_clock,next_event
from horingsklar.calendar_export import export_calendar,entries
from horingsklar.product_web import Application,LocalServer,make_handler,LISTING_URL
from horingsklar.official_source import validate_url
from test_product import FakeModel

NOW=reference_clock('2026-11-14T12:00:00+01:00')
URL='https://innlandetfylke.no/politikk/horinger/synthetic-test.123.aspx'

def fixture():
    text=('SYNTHETIC – original utviklingstekst.\n\nPlanen foreslår et nytt leserom.\n\nMålet er bedre tilgang til biblioteket.\n\n'
        'Svarfrist: 4. desember 2026.\n\nFolkemøte: 17. november 2026 kl. 18.00.\n\n'
        'Høringsinstanser: Kommuner og frivillige lag.\n\nMøtet er åpent for alle interesserte.\n\nSaksnummer: 2026/513.')
    packet=packet_from_form({'kind':'SYNTHETIC','synthetic_confirm':True,'text':text,'title':'Syntetisk bibliotekplan'},NOW)
    # Synthetic display fixture with an illustrative source link, no provenance claim.
    packet['sources'][0]['url']=URL;book=v2.ledger(packet,NOW);result=v2.resolve(book,v2.baseline(book),NOW)
    ids=[c['id'] for c in book['candidates'] if c['kind']=='passage' and c['quote'].startswith(('Planen','Målet'))]
    result.update(overview={'summary':[{'text':'Et nytt leserom skal gi bedre tilgang.','evidence':ids,'kind':'model_summary'}],
                           'feedback_request':[],'submission':[]},summary_sources=ids,summary_status='model_summary')
    return packet,book,result

class InterfacePresentation(unittest.TestCase):
    def test_hierarchy_group_binding_single_source_action_and_numbering(self):
        p,b,r=fixture();old=copy.deepcopy(r);h=card_html(p,b,r,'ARTIFICIAL',1.2,NOW);m=markdown_card(p,b,r,display_clock=NOW)
        self.assertLess(h.index('Åpne kunngjøringen'),h.index('class="draft"'))
        self.assertLess(h.index('class="scope"'),h.index('Svarfrist'));self.assertLess(h.index('Svarfrist'),h.index('Kort om høringen'))
        self.assertEqual(h.count('Åpne kunngjøringen'),1);self.assertEqual(h.count('Utkast – kontroller'),1)
        self.assertIn('Kildegrunnlag for sammendraget',h);self.assertIn('20 dager igjen',h);self.assertIn('Møte om 3 dager',h)
        self.assertLess(h.index('Analysemetode'),h.index('ARTIFICIAL'))
        for source in view(p,b,r,NOW)['sources']:
            i=source['id'];n=source['number'];self.assertIn('href="#'+i+'"',h);self.assertIn('id="'+i+'"',h)
            self.assertIn(f'[{n}](#{i})',m);self.assertIn('tabindex="-1"',h)
        self.assertEqual(r,old)

    def test_display_clock_changes_without_reusing_saved_countdown_or_mutating_json(self):
        p,b,r=fixture();before=canonical(r);later=reference_clock('2026-12-05T12:00:00+01:00')
        self.assertEqual(view(p,b,r,NOW)['deadline_relative'],'20 dager igjen')
        self.assertEqual(view(p,b,r,later)['deadline_relative'],'Fristen er passert')
        self.assertIsNone(view(p,b,r,later)['next_event'])
        self.assertEqual(view(p,b,r,NOW)['sources'],view(p,b,r,later)['sources']);self.assertEqual(canonical(r),before)
        self.assertIn('2026-12-05T12:00:00+01:00',card_html(p,b,r,'ARTIFICIAL',1,later))
        with self.assertRaises(Failure):display_clock(datetime(2026,11,14))

    def test_today_date_only_has_no_invented_cutoff_and_past_events_publications_not_next(self):
        p,b,r=fixture();today=reference_clock('2026-12-04T23:58:00+01:00')
        self.assertEqual(view(p,b,r,today)['deadline_relative'],'I dag')
        publication=copy.deepcopy(r['events'][0]);publication['role']='publication';publication['date']['value']='2027-01-01'
        r['events'].append(publication);self.assertIsNone(next_event(r,today))
        self.assertNotIn('23:59',card_html(p,b,r,'ARTIFICIAL',1,today))

    def test_missing_and_unresolved_states_are_separate_and_source_information_accessible(self):
        p,b,r=fixture();i=r['summary_sources'][0]
        r['current_field_assessment']={'states':{'feedback_request':'unresolved'}}
        r['current_field_source_information']=[{'field':'feedback_request','reason':'wording_unresolved','evidence':[i],'text':b['candidates'][0]['quote']}]
        h=card_html(p,b,r,'ARTIFICIAL',1,NOW);m=markdown_card(p,b,r,display_clock=NOW)
        for rendered in (h,m):
            self.assertIn('Ikke hentet ut fra kunngjøringen',rendered);self.assertIn('Må avklares',rendered)
            self.assertNotIn('<h3>Hva bes det om innspill til?</h3>',rendered)
            self.assertIn('Appen kunne ikke avgjøre om dette er en aktuell forespørsel om innspill.',rendered)
        self.assertEqual(r['current_field_assessment']['states']['feedback_request'],'unresolved')

    def test_submission_fallback_is_always_present_once_with_appropriate_source(self):
        for official in (True,False):
            p,b,r=fixture()
            if not official:p['sources'][0]['url']=None
            h=card_html(p,b,r,'ARTIFICIAL',0,NOW);m=markdown_card(p,b,r,display_clock=NOW)
            for text in (h,m):
                self.assertIn('Hvordan gir du innspill?',text);self.assertEqual(text.count(SUBMISSION_MISSING),1)
                self.assertIn('Sjekk før du bruker oversikten',text);self.assertIn('Informasjonen kan likevel være til stede i kilden.',text)
                self.assertNotIn('svarinstruksjoner;',text)
            if official:self.assertIn('Se kunngjøringen',h)
            else:
                self.assertIn('data-source="complete-excerpt"',h);self.assertIn('Se originalteksten',m)
                self.assertIn('id="complete-excerpt"',m)

    def test_source_uses_context_span_and_technical_details_match_stored_evidence(self):
        p,b,r=fixture();before=canonical(r);cs={c['id']:c for c in b['candidates']};i=r['deadline']['evidence'][0];c=cs[i]
        parts=fragment_context(c);self.assertEqual(''.join(parts),c['context']);self.assertEqual(parts[1],c['quote'])
        self.assertEqual(parts[0],c['context'][:c['start']-c['context_start']]);self.assertIn('Svarfrist',source_uses(r)[i])
        h=card_html(p,b,r,'ARTIFICIAL',0,NOW);m=markdown_card(p,b,r,display_clock=NOW)
        self.assertIn('Svarfrist: <mark>'+c['quote']+'</mark>.',h)
        from horingsklar.render import safe
        self.assertIn(safe(parts[0])+'**'+safe(parts[1])+'**'+safe(parts[2]),m)
        for text in (h,m):self.assertIn('Tekniske detaljer',text);self.assertIn(' · Svarfrist',text)
        bad=copy.deepcopy(c);bad['context_start']+=1;self.assertIsNone(fragment_context(bad))
        self.assertEqual(canonical(r),before)

    def test_withheld_and_unresolved_notes_use_derived_reasons_without_changing_states(self):
        p,b,r=fixture();i=r['summary_sources'][0]
        for field,reason,decision,phrase in [('feedback_request','historical_receipt','withhold','Sitatet gjelder tidligere mottatte innspill.'),
                ('individual_conversations','explicitly_unavailable','withhold','Sitatet sier at bestilling ikke er mulig.'),
                ('individual_conversations','wording_unresolved','unresolved','Appen kunne ikke avgjøre om dette er et aktuelt tilbud.')]:
            r['current_field_assessment']={'states':{field:'unresolved'}}
            r['current_field_source_information']=[{'field':field,'reason':reason,'decision':decision,'evidence':[i],'text':b['candidates'][0]['quote']}]
            before=canonical(r);h=card_html(p,b,r,'ARTIFICIAL',0,NOW);m=markdown_card(p,b,r,display_clock=NOW)
            for text in (h,m):
                self.assertIn(phrase,text);self.assertIn(('Ikke brukt som aktuell forespørsel' if field=='feedback_request' else 'Ikke brukt som aktuelt tilbud') if decision=='withhold' else 'Må avklares',text)
            if decision=='withhold':self.assertNotIn('Må avklares',h);self.assertNotIn('Aktuelt tilbud om samtale',h)
            self.assertEqual(field_notes(r)[0]['decision'],decision);self.assertEqual(canonical(r),before)

    def test_missing_year_and_unclear_time_have_no_calendar_action(self):
        p,b,r=fixture();r['deadline']['date']={'state':'unclear','value':None,'reasons':['missing_year']}
        h=card_html(p,b,r,'ARTIFICIAL',1,NOW);self.assertIn('År mangler i teksten',h);self.assertNotIn('data-calendar="deadline"',h)
        with self.assertRaises(Failure):export_calendar(p,r,'deadline')

class CalendarExport(unittest.TestCase):
    def test_all_day_marker_and_no_invented_end_or_cutoff(self):
        p,b,r=fixture();content=export_calendar(p,r,'deadline').decode('utf-8')
        self.assertIn('DTSTART;VALUE=DATE:20261204\r\n',content);self.assertIn('heldagsmarkør',content)
        self.assertNotIn('DTEND',content);self.assertNotIn('DURATION',content);self.assertNotIn('2359',content)
        self.assertIn('TRANSP:TRANSPARENT',content);self.assertIn('URL:'+URL,content)
        self.assertNotIn('ATTENDEE',content);self.assertNotIn('ORGANIZER',content)

    def test_timezone_correct_winter_summer_and_no_meeting_duration(self):
        p,b,r=fixture();content=export_calendar(p,r,'event-0').decode();self.assertIn('DTSTART:20261117T170000Z',content)
        r['events'][0]['date']['value']='2026-07-14';content=export_calendar(p,r,'event-0').decode()
        self.assertIn('DTSTART:20260714T160000Z',content);self.assertNotIn('DTEND',content)

    def test_dst_nonexistent_ambiguous_and_unclear_times_are_not_exported(self):
        p,b,r=fixture()
        for day in ('2026-03-29','2026-10-25'):
            r['events'][0]['date']['value']=day;r['events'][0]['time']['value']='02:30'
            with self.assertRaises(Failure):export_calendar(p,r,'event-0')
        r['deadline']['time']={'state':'unclear','value':None,'reasons':['unsupported_time_syntax']}
        with self.assertRaises(Failure):export_calendar(p,r,'deadline')

    def test_escaping_utf8_folding_crlf_and_stable_identity(self):
        p,b,r=fixture();p['sources'][0]['locator']='Plan, del; A\\B\nX-FAKE: tekst '+('Æøå'*80)
        a=export_calendar(p,r,'deadline');z=export_calendar(p,r,'deadline');self.assertEqual(a,z)
        self.assertTrue(a.endswith(b'\r\n'));self.assertNotIn(b'\n',a.replace(b'\r\n',b''))
        for line in a.split(b'\r\n'):self.assertLessEqual(len(line),75);line.decode('utf-8')
        unfolded=a.decode().replace('\r\n ','');self.assertIn('Plan\\, del\\; A\\\\B\\nX-FAKE:',unfolded)
        self.assertNotIn('\r\nX-FAKE:',unfolded)
        self.assertEqual(unfolded.count('BEGIN:VEVENT'),1);self.assertEqual(unfolded.count('UID:'),1)

class InterfaceHTTP(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);root=Path(self.tmp.name)
        self.model=FakeModel(root);self.app=Application(ProductService(root,self.model));self.server=LocalServer(('127.0.0.1',0),make_handler(self.app))
        threading.Thread(target=self.server.serve_forever,daemon=True).start();self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        self.base='http://127.0.0.1:'+str(self.server.server_port)
        p,b,r=fixture();self.original=canonical(r);out=root/'saved';out.mkdir();self.out=out
        meta={'status':'saved','model_calls':0,'method':'deterministic-v2-1','elapsed_seconds':.1}
        for key,value in [('packet',p),('ledger',b),('result',r),('metadata',meta),('decision',{})]:(out/(key+'.json')).write_bytes(canonical(value))
        self.app.jobs['saved']={'id':'saved','status':'saved','message':'Lagret','stage':'save','started':0,
            'answer':{'directory':str(out),'metadata':meta,'result':r,'card_html':'stale card'}}
    def request(self,path,body=None):
        return urllib.request.urlopen(urllib.request.Request(self.base+path,data=None if body is None else canonical(body),
            headers={'X-Horingsklar-Token':self.app.token,'X-Horingsklar-Session':'ui-tab','Content-Type':'application/json'}))
    def test_current_card_json_and_calendar_downloads_are_read_only(self):
        with patch('horingsklar.product_web.display_clock',return_value=NOW):
            with self.request('/api/jobs/saved') as response:job=json.load(response)
        self.assertIn('20 dager igjen',job['card_html']);self.assertEqual(job['display']['reference_clock'],NOW.isoformat())
        with self.request('/api/jobs/saved/json') as response:data=json.load(response)
        self.assertEqual(canonical(data['result']),self.original);self.assertEqual(data['display']['timezone'],'Europe/Oslo')
        with self.request('/api/jobs/saved/calendar/deadline') as response:
            self.assertIn('text/calendar',response.headers['Content-Type']);self.assertIn(b'VALUE=DATE',response.read())
        with self.assertRaises(urllib.error.HTTPError):self.request('/api/jobs/saved/calendar/unknown')
        self.assertEqual(self.model.calls,0);self.assertEqual((self.out/'result.json').read_bytes(),self.original)

    def test_return_to_url_draft_clears_old_job_and_only_explicit_fetch_supplies_preview(self):
        from test_url_workflow import record
        self.app.fetcher=Mock(return_value=record())
        revision=0
        for kind in ('SYNTHETIC','REAL_EXCERPT'):
            with self.subTest(kind=kind):
                revision+=1
                manual={'input_route':'manual','kind':kind,'text':'SYNTHETIC – original manual navigation fixture.',
                        'preview_id':'old-preview','privacy_confirm':True,'confirmed_revision':revision}
                with self.request('/api/session',{'revision':revision,'form':manual}):pass
                self.app.sessions['ui-tab']['job_id']='saved'
                revision+=1
                clean={'input_route':'url','fetch_url':URL,'text':'','title':'','preview_id':None,
                       'source_details':None,'privacy_confirm':False,'confirmed_revision':None}
                with self.request('/api/session',{'revision':revision,'form':clean,'example':''}):pass
                with self.request('/api/session') as response:state=json.load(response)
                self.assertEqual(state['form'],clean);self.assertIsNone(state['job']);self.assertIsNone(state['fetch'])
                self.assertEqual(self.app.fetcher.call_count,0 if kind=='SYNTHETIC' else 1)
                revision+=1
                with self.request('/api/fetch',{'revision':revision,'url':URL}):pass
                end=time.monotonic()+3
                while True:
                    with self.request('/api/session') as response:state=json.load(response)
                    if state['fetch']['status']!='running' or time.monotonic()>end:break
                    time.sleep(.01)
                self.assertEqual(state['fetch']['status'],'saved');self.assertIsNone(state['job'])
                self.assertEqual(state['form']['text'],record()['text']);self.assertNotEqual(state['form']['preview_id'],'old-preview')
                self.assertFalse(state['form']['privacy_confirm']);self.assertIsNone(state['form']['confirmed_revision'])
        self.assertEqual(self.app.fetcher.call_count,2);self.assertEqual(self.model.calls,0)
    def test_listing_input_is_a_useful_error_without_fetching_or_changing_article_policy(self):
        self.app.fetcher=Mock()
        with self.assertRaises(urllib.error.HTTPError) as err:self.request('/api/fetch',{'url':LISTING_URL,'revision':1})
        data=json.load(err.exception);self.assertEqual(data['code'],'source_listing_page');self.assertIn('Dette er oversiktssiden.',data['error'])
        self.app.fetcher.assert_not_called();self.assertEqual(self.model.calls,0)
        with self.assertRaises(Failure):validate_url(LISTING_URL)
    def test_cancelled_fetch_does_not_publish_a_preview_or_generate(self):
        release=threading.Event();entered=threading.Event()
        from test_url_workflow import record
        def fetch(url):entered.set();release.wait(3);return record()
        self.app.fetcher=fetch
        try:
            with self.request('/api/fetch',{'url':URL,'revision':1}):pass
            self.assertTrue(entered.wait(1))
            with self.request('/api/cancel-fetch',{}):pass
            with self.request('/api/session') as response:self.assertEqual(json.load(response)['fetch']['status'],'cancelled')
        finally:release.set()
        self.assertEqual(self.model.calls,0)
