"""Original synthetic HTML and focused URL/overview/audience controls. No live model."""
import copy
from datetime import datetime,timezone
from email.message import Message
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch,Mock

from horingsklar import v2
from horingsklar.common import Failure,canonical,reference_clock,sha,text_hash
from horingsklar.official_source import POLICY,extract_article,validate_url,public_addresses,download,fetch_notice
from horingsklar.product_contract import packet_from_form,output_schema,messages,adapt,resolve_proposal
from horingsklar.narrative_review import submission_evidence,summary_evidence
from horingsklar.audience_evidence import eligible_audiences
from horingsklar.product import ProductService,card_html
from horingsklar.product_render import markdown_card
from horingsklar.product_web import Application,LocalServer,make_handler
from test_product import FakeModel

URL='https://innlandetfylke.no/politikk/horinger/synthetic-test.123.aspx'
CLOCK=reference_clock('2026-11-13T14:00:00+01:00')
HTML='''<html><nav>Navigation must disappear</nav><article class="artikkel">
<header><h1>Syntetisk høring om bibliotekplan</h1></header><section class="ingress"><p>SYNTHETIC – egen utviklingstekst.</p></section>
<section class="tekst"><p>Planen foreslår lengre åpningstid ved bibliotekene for å gi bedre tilgang.</p>
<p>Høringsfrist: 8.desember 2026.</p><p>Send skriftlige innspill til test@example.invalid.</p>
<p>Høringsinstanser: Kommuner og frivillige organisasjoner, unntatt avdelinger utenfor regionen.</p>
<p>Folkemøtet er åpent for alle interesserte.</p><p>En kvalifikasjon må beholdes, også med <em>vektlagt tekst</em>.</p>
<figure>Fotograf: Artificial name</figure><div class="contact">Kontaktperson: Artificial name 12345678</div>
<p><a href="/filer/synthetic-plan.pdf">Et vedlegg</a></p></section><div class="byline">Sist endret 1. oktober</div></article>
<footer>Repeated contact 12345678</footer></html>'''.encode('utf-8')


def record():
    article=extract_article(HTML,URL)
    return {**article,'requested_url':URL,'source_url':URL,'publisher':POLICY['publisher'],
            'retrieved_at':CLOCK.isoformat(),'html_sha256':sha(HTML),'extracted_sha256':text_hash(article['text']),
            'policy_version':POLICY['policy_version'],'attachments_analyzed':False}


def book_for(text):
    packet=packet_from_form({'text':'SYNTHETIC – original utviklingstekst.\n\n'+text,
                             'title':'Syntetisk eksempel','kind':'SYNTHETIC','synthetic_confirm':True},CLOCK)
    return packet,v2.ledger(packet,CLOCK)


def payload(book):
    return {'temporal':{c['id']:{'role':'unresolved','reason':None} for c in book['candidates'] if c['kind']=='date'},
            'audience':[],'event_audience':[],'case_reference':[],'subject':None,
            'summary':[],'feedback_request':[],'submission':[]}


class SourceFetch(unittest.TestCase):
    def test_article_metadata_paragraphs_contact_exclusion_and_attachment_nonfetch(self):
        result=extract_article(HTML,URL)
        self.assertEqual(result['title'],'Syntetisk høring om bibliotekplan')
        self.assertIn('kvalifikasjon må beholdes, også med vektlagt tekst',result['text'])
        self.assertIn('\n\nHøringsfrist',result['text'])
        for unwanted in ('Navigation','Fotograf','Artificial name','12345678','test@example.invalid','Sist endret'):
            self.assertNotIn(unwanted,result['text'])
        self.assertEqual(result['attachments'],['https://innlandetfylke.no/filer/synthetic-plan.pdf'])
        self.assertEqual(result['preprocessing']['email_addresses'],1)
        with patch('horingsklar.official_source.download',return_value=(HTML,URL,'utf-8')) as network:
            fetched=fetch_notice(URL)
        self.assertEqual(network.call_count,1);self.assertFalse(fetched['attachments_analyzed'])
        self.assertEqual(fetched['html_sha256'],sha(HTML));self.assertTrue(fetched['retrieved_at'])

    def test_url_rejections_and_preserved_meaningful_query(self):
        self.assertEqual(validate_url(URL+'?view=full').query,'view=full')
        for bad in ('file:///x','data:text/html,x','http://innlandetfylke.no/politikk/horinger/x.aspx',
                    URL.replace('innlandetfylke.no','innlandetfylke.no.evil.invalid'),
                    URL.replace('innlandetfylke.no','user:secret@innlandetfylke.no'),
                    URL.replace('innlandetfylke.no','127.0.0.1'),URL.replace('.aspx','.pdf'),
                    URL.replace('synthetic-test.123.aspx','%2e%2e/other.aspx'),URL+'#fragment'):
            with self.subTest(url=bad),self.assertRaises(Failure):validate_url(bad)

    def test_private_dns_and_redirect_destination_are_rejected(self):
        with patch('socket.getaddrinfo',return_value=[(0,0,0,'',('127.0.0.1',443))]):
            with self.assertRaisesRegex(Failure,'source_private_destination'):public_addresses('innlandetfylke.no')
        connection=Mock();response=Mock(status=302);response.getheader.return_value='https://127.0.0.1/private'
        connection.getresponse.return_value=response
        with patch('horingsklar.official_source.public_addresses',return_value=['8.8.8.8']),patch('http.client.HTTPSConnection',return_value=connection):
            with self.assertRaisesRegex(Failure,'unsupported_source_url'):download(URL,time.monotonic()+2,threading.Event(),[])
        self.assertEqual(connection.request.call_count,1)

    def test_unsupported_oversized_and_long_articles_are_not_truncated(self):
        for content_type,length in [('application/pdf','100'),('text/html',str(POLICY['max_bytes']+1))]:
            connection=Mock();response=Mock(status=200)
            response.getheader.side_effect=lambda name,default=None: {'Content-Type':content_type,'Content-Length':length}.get(name,default)
            connection.getresponse.return_value=response
            with patch('horingsklar.official_source.public_addresses',return_value=['8.8.8.8']),patch('http.client.HTTPSConnection',return_value=connection):
                with self.assertRaises(Failure):download(URL,time.monotonic()+2,threading.Event(),[])
            response.read1.assert_not_called()
        huge=b'<article class="artikkel"><h1>Synthetic</h1><p>'+b'x'*20001+b'</p></article>'
        with self.assertRaisesRegex(Failure,'source_text_too_long'):extract_article(huge,URL)
        with patch.dict(POLICY,timeout_seconds=.02),patch('horingsklar.official_source.download',side_effect=lambda *args:time.sleep(.1)):
            with self.assertRaisesRegex(Failure,'source_fetch_timeout'):fetch_notice(URL)

    def test_streaming_byte_limit_and_redirect_hop_limit(self):
        connection=Mock();response=Mock(status=200)
        response.getheader.side_effect=lambda name,default=None:{'Content-Type':'text/html'}.get(name,default)
        response.read1.side_effect=[b'abcdefgh',b'i'];connection.getresponse.return_value=response
        with patch.dict(POLICY,max_bytes=8),patch('horingsklar.official_source.public_addresses',return_value=['8.8.8.8']),patch('http.client.HTTPSConnection',return_value=connection):
            with self.assertRaisesRegex(Failure,'source_too_large'):download(URL,time.monotonic()+2,threading.Event(),[])
        response=Mock(status=302);response.getheader.return_value=URL;connection.getresponse.return_value=response
        with patch('horingsklar.official_source.public_addresses',return_value=['8.8.8.8']),patch('http.client.HTTPSConnection',return_value=connection):
            with self.assertRaisesRegex(Failure,'source_redirect_limit'):download(URL,time.monotonic()+2,threading.Event(),[])

    def test_allowed_redirect_keeps_the_final_url_and_query(self):
        first=Mock(status=302);first.getheader.return_value=URL+'?view=full'
        second=Mock(status=200);second.getheader.side_effect=lambda name,default=None:{'Content-Type':'text/html'}.get(name,default)
        second.headers=Message();second.headers['Content-Type']='text/html; charset=utf-8';second.read1.side_effect=[HTML,b'']
        connections=[Mock(),Mock()];connections[0].getresponse.return_value=first;connections[1].getresponse.return_value=second
        with patch('horingsklar.official_source.public_addresses',return_value=['8.8.8.8']),patch('http.client.HTTPSConnection',side_effect=connections):
            raw,actual,encoding=download(URL,time.monotonic()+2,threading.Event(),[])
        self.assertEqual(raw,HTML);self.assertEqual(actual,URL+'?view=full')
        self.assertEqual(connections[1].request.call_args.args[1],'/politikk/horinger/synthetic-test.123.aspx?view=full')


class AudienceOverview(unittest.TestCase):
    def test_actual_prompt_exposes_shared_eligibility_without_losing_literal_context(self):
        for text in ('Frist for innspill er 4. desember 2026.\n\nÅpent møte',
                     'Vi ber kommuner om innspill til åpningstidene.\n\nSend skriftlige innspill via svarskjemaet.\n\nMøtet er åpent for alle interesserte.'):
            packet,book=book_for(text);schema=output_schema(book);chat=messages(packet,book,schema)
            data=json.loads(chat[1]['content']);eligible=data['eligible_evidence']
            for field,ids in eligible_audiences(book).items():
                self.assertEqual(set(eligible[field]),ids)
                self.assertEqual(set(schema['properties'][field]['items'].get('enum',[])),ids)
            self.assertEqual(set(eligible['submission']),submission_evidence(book))
            self.assertEqual(set(eligible['summary']),summary_evidence(book))
            for field in ('summary','submission'):
                variants=schema['properties'][field]['items'].get('anyOf',[])
                self.assertEqual({row['properties']['evidence']['const'][0] for row in variants},set(eligible[field]))
            self.assertEqual([c['quote'] for c in data['candidates']],[c['quote'] for c in book['candidates']])
            self.assertEqual(set(data['contexts'].values()),{c['context'] for c in book['candidates']})
            self.assertNotIn('output_schema',data)
            self.assertIn('even without a question mark',chat[0]['content'])
            self.assertNotIn('Vi ber om innspill til åpningstidene',chat[0]['content'])
            for field in ('summary','feedback_request','submission'):
                for row in schema['properties'][field]['items'].get('anyOf',[]):
                    self.assertEqual(len(row['properties']['evidence']['const']),1)

    def test_positive_and_negative_audience_eligibility_shared_by_schema_and_adapter(self):
        controls=[('Frist for innspill er 4. desember 2026.\n\nÅpent møte\n\nInnspill merkes med «2025/321».',False,False),
                  ('Høringsinstanser: Kommuner og frivillige organisasjoner.',True,False),
                  ('Vi ber kommuner og organisasjoner om skriftlige merknader innen 8.desember 2026.',True,False),
                  ('Medlemmer av strandlaget inviteres til webinar.',False,True),
                  ('Høringsinstanser:\nRegionale kulturforeninger, inkludert små avdelinger.\nUnntatt avdelinger utenfor regionen.',True,False),
                  ('Åpent møte for regionale produsentlag',False,True),
                  ('Høringsinstanser: Kommuner.\n\nFolkemøtet er åpent for alle interesserte.',True,True)]
        for text,respondents,attendees in controls:
            with self.subTest(text=text):
                _,book=book_for(text);eligible=eligible_audiences(book);schema=output_schema(book)
                self.assertEqual(bool(eligible['audience']),respondents);self.assertEqual(bool(eligible['event_audience']),attendees)
                for field in ('audience','event_audience'):
                    items=schema['properties'][field]['items'];self.assertEqual(set(items.get('enum',[])),eligible[field])
                bad=next((c['id'] for c in book['candidates'] if c['kind']=='passage' and c['id'] not in eligible['audience']),None)
                if bad:
                    proposal=payload(book);proposal['audience']=[bad]
                    with self.assertRaisesRegex(Failure,'product_unsupported_audience_evidence'):adapt(canonical(proposal),book)
                self.assertEqual(adapt(canonical(payload(book)),book)['audience'],[])

    def test_bounded_norwegian_statements_keep_citations_in_html_markdown_json(self):
        packet,book=book_for('Planen foreslår bedre åpningstid for bibliotekene.')
        ident=next(c['id'] for c in book['candidates'] if c['quote'].startswith('Planen'))
        basis=next(c['quote'] for c in book['candidates'] if c['id']==ident)
        proposal=payload(book);proposal['summary']=[{'basis':basis,'text':'Planen foreslår bedre åpningstid.','evidence':[ident]}]
        result=resolve_proposal(book,adapt(json.dumps(proposal,ensure_ascii=False).encode('utf-8'),book),CLOCK)
        self.assertFalse(result['narrative_semantics_verified'])
        for rendered in (card_html(packet,book,result,'ARTIFICIAL',.01),markdown_card(packet,book,result)):
            self.assertIn('Planen foreslår bedre åpningstid',rendered);self.assertIn(ident,rendered)
        for change,code in [({'text':'x'*361,'evidence':[ident]},'overview_statement_text'),
                            ({'text':' '*361+'x','evidence':[ident]},'overview_statement_text'),
                            ({'text':'Tekst\u202e','evidence':[ident]},'overview_statement_text'),
                            ({'text':'Kort norsk tekst.','evidence':['unknown']},'overview_statement_evidence'),
                            ({'text':'Kort norsk tekst.','evidence':[ident,ident]},'overview_statement_evidence'),
                            ({'text':'Kort norsk tekst.','evidence':[]},'overview_statement_evidence')]:
            altered=copy.deepcopy(proposal);altered['summary']=[{'basis':basis,**change}]
            with self.assertRaisesRegex(Failure,code):adapt(canonical(altered),book)

    def test_summary_requires_exact_quote_binding_and_rejects_heading_only_support(self):
        _,book=book_for('Hovedtiltak er å:\n\nPlanen foreslår flere åpningstimer for å bedre tilgjengeligheten.')
        passages={c['quote']:c['id'] for c in book['candidates'] if c['kind']=='passage'}
        heading='Hovedtiltak er å:';full='Planen foreslår flere åpningstimer for å bedre tilgjengeligheten.'
        self.assertNotIn(passages[heading],summary_evidence(book));self.assertIn(passages[full],summary_evidence(book))
        p=payload(book);p['summary']=[{'basis':full,'evidence':[passages[heading]],'text':'Planen gir bedre tilgjengelighet.'}]
        with self.assertRaisesRegex(Failure,'overview_quote_binding'):adapt(canonical(p),book)
        p['summary'][0]['basis']=heading
        with self.assertRaisesRegex(Failure,'overview_summary_evidence'):adapt(canonical(p),book)
        p['summary'][0].update(basis=full,evidence=[passages[full]])
        self.assertTrue(adapt(canonical(p),book)['overview']['summary'])

    def test_wrapped_audience_exception_cannot_be_lost_by_selecting_only_its_first_line(self):
        _,book=book_for('Høringsinstanser: Kommuner og organisasjoner.\nUnntatt avdelinger utenfor regionen.')
        eligible=eligible_audiences(book)['audience']
        selected=[c for c in book['candidates'] if c['id'] in eligible]
        self.assertTrue(selected);self.assertTrue(all('Unntatt avdelinger' in c['quote'] for c in selected))
        proposal=payload(book);proposal['audience']=[selected[0]['id']]
        result=resolve_proposal(book,adapt(canonical(proposal),book),CLOCK)
        self.assertEqual(result['audience']['state'],'known');self.assertIn('Unntatt avdelinger',result['audience']['value'])

    def test_url_confirmation_is_truthful_and_bound_to_the_exact_preview(self):
        form={'kind':'OFFICIAL_URL','text':record()['text'],'title':record()['title'],'privacy_confirm':True,
              'confirmed_revision':2,'draft_revision':2}
        packet=packet_from_form(form,CLOCK,record(),'agent_development')
        self.assertIsNone(packet['sources'][0]['review']);self.assertEqual(packet['input_kind'],'OFFICIAL_URL')
        confirmation=packet['provenance']['privacy_confirmation'];self.assertEqual(confirmation['actor'],'agent_development')
        self.assertEqual(confirmation['preview_sha256'],text_hash(form['text']))
        for edit,code in [({'privacy_confirm':False},'preview_privacy_confirmation_required'),
                          ({'draft_revision':3},'preview_confirmation_stale')]:
            with self.assertRaisesRegex(Failure,code):packet_from_form({**form,**edit},CLOCK,record(),'user')
        with self.assertRaisesRegex(Failure,'url_preview_unavailable'):packet_from_form(form,CLOCK)

    def test_an_observed_date_citation_gap_is_retained_and_marked_partial(self):
        packet,book=book_for('Svarfrist: 8.desember 2026.\n\nSkriftlige innspill leveres i svarskjemaet.')
        ident=next(c['id'] for c in book['candidates'] if c['kind']=='passage' and c['quote'].startswith('Skriftlige'))
        proposal=payload(book);text='Frist for innspill er 8. desember 2026.'
        basis=next(c['quote'] for c in book['candidates'] if c['id']==ident)
        proposal['summary']=[{'basis':basis,'text':text,'evidence':[ident]}]
        result=resolve_proposal(book,adapt(canonical(proposal),book),CLOCK)
        self.assertTrue(result['partial_review_draft']);self.assertEqual(result['status'],'needs_review')
        self.assertEqual(result['overview']['summary'][0]['text'],text)
        self.assertEqual(result['overview_review']['warnings'][0]['code'],'narrative_date_not_in_cited_passage')
        self.assertIn('Kildekontroll nødvendig',card_html(packet,book,result,'ARTIFICIAL',.01))
        self.assertIn('Kildekontroll nødvendig',markdown_card(packet,book,result))
        proposal['summary']=[];proposal['submission']=[{'basis':basis,'text':'Innspill merkes med «2026/215».','evidence':[ident]}]
        result=resolve_proposal(book,adapt(canonical(proposal),book),CLOCK)
        self.assertEqual(result['overview_review']['warnings'][0]['code'],'narrative_reference_not_in_cited_passage')

    def test_submission_cannot_cite_a_proposal_or_deadline_only_passage(self):
        _,book=book_for('Planen foreslår bedre åpningstid.\n\nSvarfrist: 8.desember 2026.\n\nSend skriftlige innspill via svarskjemaet.')
        passages={c['quote']:c['id'] for c in book['candidates'] if c['kind']=='passage'}
        correct=passages['Send skriftlige innspill via svarskjemaet.']
        schema=output_schema(book)
        self.assertEqual(schema['properties']['submission']['items']['anyOf'][0]['properties']['evidence']['const'],[correct])
        bad=payload(book);bad['submission']=[{'basis':'Svarfrist: 8.desember 2026.','text':'Send innspill via svarskjemaet.','evidence':[passages['Svarfrist: 8.desember 2026.']]}]
        with self.assertRaisesRegex(Failure,'overview_submission_evidence'):adapt(canonical(bad),book)
        bad['submission'][0].update(evidence=[correct],basis='Send skriftlige innspill via svarskjemaet.');self.assertTrue(adapt(canonical(bad),book)['overview']['submission'])


class URLHTTP(unittest.TestCase):
    def test_fetch_refresh_confirmation_analysis_and_exports_are_one_session(self):
        with tempfile.TemporaryDirectory() as temporary:
            model=FakeModel(Path(temporary));service=ProductService(Path(temporary),model=model,development=True)
            fetcher=Mock(return_value=record());app=Application(service,fetcher=fetcher)
            server=LocalServer(('127.0.0.1',0),make_handler(app));threading.Thread(target=server.serve_forever,daemon=True).start()
            base='http://127.0.0.1:'+str(server.server_port)
            headers={'X-Horingsklar-Token':app.token,'X-Horingsklar-Session':'url-tab','Content-Type':'application/json'}
            def request(path,body=None):
                with urllib.request.urlopen(urllib.request.Request(base+path,data=None if body is None else json.dumps(body).encode(),headers=headers)) as response:return json.load(response)
            try:
                state=request('/api/fetch',{'revision':1,'url':URL})
                deadline=time.monotonic()+3
                while state['fetch']['status']=='running' and time.monotonic()<deadline:time.sleep(.01);state=request('/api/session')
                self.assertEqual(state['fetch']['status'],'saved');self.assertEqual(model.calls,0)
                form=state['form'];self.assertEqual(form['publisher'],POLICY['publisher'])
                self.assertEqual(request('/api/session')['form'],form);self.assertEqual(fetcher.call_count,1)
                with self.assertRaises(urllib.error.HTTPError):request('/api/analyse',{'action_id':'missing','revision':1,'form':form})
                form.update(privacy_confirm=True,confirmed_revision=2,mode='baseline')
                request('/api/session',{'revision':2,'form':form})
                changed={**form,'text':form['text']+'\nEndret tekst.'}
                request('/api/session',{'revision':3,'form':changed})
                with self.assertRaises(urllib.error.HTTPError):request('/api/analyse',{'action_id':'stale','revision':3,'form':changed})
                form={**changed,'confirmed_revision':4};request('/api/session',{'revision':4,'form':form})
                with self.assertRaises(urllib.error.HTTPError):request('/api/analyse',{'action_id':'changed-without-new-confirmation','revision':4,'form':{**form,'text':'A different preview'}})
                body={'action_id':'one-analysis','revision':4,'form':form};job=request('/api/analyse',body)
                while job['status']=='running' and time.monotonic()<deadline:time.sleep(.01);job=request('/api/jobs/'+job['id'])
                self.assertEqual(job['status'],'saved');self.assertEqual(model.calls,0)
                data=request('/api/jobs/'+job['id']+'/json');self.assertIsNone(data['packet']['sources'][0]['review'])
                self.assertEqual(data['packet']['provenance']['privacy_confirmation']['actor'],'agent_development')
                self.assertTrue(data['packet']['provenance']['edited']);self.assertFalse(data['packet']['provenance']['attachments_analyzed'])
                self.assertEqual(request('/api/analyse',body)['id'],job['id']);self.assertEqual(request('/api/session')['job']['id'],job['id'])
                self.assertEqual(service.allowance.used(),0)
            finally:server.shutdown();server.server_close();service.close()
