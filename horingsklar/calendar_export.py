"""Download-only RFC 5545 markers. No accounts, invitations or inferred ends."""
from datetime import datetime,timezone
from urllib.parse import quote
from .common import canonical,sha,Failure
from .presentation_time import calendar_start,ROLES

def entries(result):
    rows=[('deadline','Svarfrist',result['deadline'])]
    rows += [(f'event-{i}',ROLES[e['role']],e) for i,e in enumerate(result['events']) if e.get('role') in ROLES]
    return [(key,label,group) for key,label,group in rows if calendar_start(group) is not None]

def text(value):
    return str(value).replace('\\','\\\\').replace('\r\n','\n').replace('\r','\n').replace('\n','\\n').replace(';','\\;').replace(',','\\,')

def fold(line):
    rows=[];part='';size=0
    for char in line:
        n=len(char.encode('utf-8'))
        if size+n>75:rows.append(part);part=' ';size=1
        part+=char;size+=n
    rows.append(part);return '\r\n'.join(rows)

def export_calendar(packet,result,key):
    row=next((r for r in entries(result) if r[0]==key),None)
    if row is None:raise Failure('calendar_entry_unavailable')
    _,label,group=row;start=calendar_start(group);source=packet['sources'][0]
    uid=sha(canonical({'binding':result['binding'],'entry':key,'evidence':group['evidence']}))+'@horingsklar.local'
    stamp=datetime.fromisoformat(result['reference_clock']).astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    all_day=not isinstance(start,datetime)
    description=['Kontrollutkast. Basert på kunngjøringen; vedlegg er ikke analysert.',
                 'Heldagsmarkør: klokkeslett er ikke oppgitt. Markøren er ikke et fristtidspunkt.' if all_day else 'Tidspunkt tolket i Europe/Oslo. Sluttid og varighet er ikke oppgitt og er ikke lagt til.']
    if source.get('url'):description.append('Offisiell kilde: '+source['url'])
    else:description.append('Ingen offisiell kildeadresse er registrert for dette utdraget.')
    title=label+' – '+source['locator']+(' (heldagsmarkør)' if all_day else '')
    lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Horingsklar//Notice markers//NB','CALSCALE:GREGORIAN',
           'BEGIN:VEVENT','UID:'+uid,'DTSTAMP:'+stamp,
           'DTSTART;VALUE=DATE:'+start.strftime('%Y%m%d') if all_day else 'DTSTART:'+start.strftime('%Y%m%dT%H%M%SZ'),
           'SUMMARY:'+text(title),'DESCRIPTION:'+text('\n'.join(description)),'TRANSP:TRANSPARENT']
    if source.get('url'):lines.append('URL:'+quote(source['url'],safe=':/%?=&'))
    lines+=['END:VEVENT','END:VCALENDAR']
    return ('\r\n'.join(fold(line) for line in lines)+'\r\n').encode('utf-8')
