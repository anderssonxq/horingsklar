"""Versioned product URL provenance: machine retrieval plus one exact preview confirmation."""
from datetime import datetime,timezone
import re

from .admission import require,validate_source,privacy_backstop
from .common import canonical,text_hash,MAX_PACKET_BYTES
from .official_source import POLICY,validate_url


def packet_from_preview(form,clock,record,actor):
    require(isinstance(record,dict),'url_preview_unavailable')
    require(form.get('privacy_confirm') is True,'preview_privacy_confirmation_required')
    require(type(form.get('confirmed_revision')) is int and form['confirmed_revision']==form.get('draft_revision'),
            'preview_confirmation_stale')
    require(actor in ('user','agent_development'),'invalid_confirmation_actor')
    require(form.get('confirmation_action','legacy_preview_confirmation') in ('legacy_preview_confirmation','confirm_preview_and_analyse'),'invalid_confirmation_action')
    text=form.get('text');require(isinstance(text,str),'invalid_form')
    digest=text_hash(text);validate_url(record['source_url']);validate_url(record['requested_url'])
    require(record['policy_version']==POLICY['policy_version'] and record['publisher']==POLICY['publisher']
            and record['attachments_analyzed'] is False,'url_preview_unavailable')
    for field in ('html_sha256','extracted_sha256'):
        require(isinstance(record[field],str) and re.fullmatch('[a-f0-9]{64}',record[field]),'url_preview_unavailable')
    retrieved=datetime.fromisoformat(record['retrieved_at'])
    require(retrieved.tzinfo is not None and retrieved<=clock,'invalid_provenance_date')
    source={'source_id':'s1','text':text,'text_sha256':digest,'url':record['source_url'],
            'locator':form.get('title',record['title']),'publisher':record['publisher'],
            'captured_on':retrieved.date().isoformat(),'review':None}
    validate_source(source,clock)
    packet={'schema_version':2,'input_kind':'OFFICIAL_URL','packet_id':'notice_'+digest[:16],'sources':[source],
        'provenance':{k:record[k] for k in ('requested_url','source_url','publisher','retrieved_at','html_sha256',
                     'extracted_sha256','policy_version','extraction_version','preprocessing','attachments_analyzed')}}
    packet['provenance']['attachment_count']=len(record['attachments'])
    packet['provenance'].update(preview_sha256=digest,edited=digest!=record['extracted_sha256'],
        privacy_confirmation={'actor':actor,'scope':'exact_preview_no_identifying_personal_data',
                              'action':form.get('confirmation_action','legacy_preview_confirmation'),
                              'preview_sha256':digest,'revision':form['draft_revision'],
                              'confirmed_at':datetime.now(timezone.utc).isoformat()})
    require(len(canonical(packet))<=MAX_PACKET_BYTES,'input_too_large')
    # The machine hashes are validated metadata. Every user-controlled source field
    # keeps the same privacy backstop; no human rights/provenance reviews are asserted.
    privacy_backstop({'packet_id':packet['packet_id'],'sources':[source]},generated_packet_id=packet['packet_id'])
    privacy_backstop({key:packet['provenance'][key] for key in ('requested_url','source_url','publisher','retrieved_at')})
    return packet
