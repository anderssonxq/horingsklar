"""Original synthetic transport/page-limit fixture. Dev dependency: reportlab.

Uncompressed PDF comments deliberately exercise file size, not image complexity.
The content is agent-authored, not a real plan, human review or independent gold.
"""
import argparse
from io import BytesIO
import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader,PdfWriter
from horingsklar.common import sha

GENERATOR='large-pdf-original-1'
QUESTION='Hvor bred skal den nye gangbrua over Elvebekken være?'


def build(destination,pages=100,padding_bytes=90000):
    buffer=BytesIO();c=canvas.Canvas(buffer,pagesize=A4,invariant=1,pageCompression=0)
    target=min(91,pages)
    for number in range(1,pages+1):
        c.setFont('Helvetica-Bold',17);c.drawString(42,790,'Original syntetisk plan for turstier')
        c.setFont('Helvetica',11)
        lines=['Agentforfattet utviklingsdokument. Ingen virkelig plan eller faktiske personer.',
            'Dette er ikke en menneskelig gjennomgått kilde eller en uavhengig fasit.',
            'Vanlige stier skal vedlikeholdes uten at vegetasjonen langs kanten fjernes.',
            'Stienes overflate kontrolleres i den vanlige driften.']
        if number==target:lines += ['Den nye gangbrua over Elvebekken skal være fire meter bred.',
            'Brua skal brukes av gående og syklende på vei til parken.',
            'Bygging kan bare starte etter at vannføringen er undersøkt.']
        y=740
        for line in lines:c.drawString(42,y,line);y-=25
        c.drawString(42,45,'Original syntetisk utviklingstekst')
        c.drawRightString(550,45,str(number-1) if number>1 else 'i')
        if padding_bytes:c._code.append('% original synthetic file-size control '+('x'*padding_bytes))
        c.showPage()
    c.save();writer=PdfWriter();writer.append(PdfReader(BytesIO(buffer.getvalue())))
    writer.metadata=None;writer.add_metadata({'/Title':'Original syntetisk turstiplan','/Producer':'Horingsklar synthetic generator'})
    writer.set_page_label(0,0,prefix='i')
    if pages>1:writer.set_page_label(1,pages-1,style='/D',start=1)
    destination=Path(destination);destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open('xb') as f:writer.write(f)
    raw=destination.read_bytes()
    manifest={'schema_version':1,'generator_id':GENERATOR,'id':GENERATOR,'kind':'original_project_synthetic',
        'filename':destination.name,'sha256':sha(raw),'bytes':len(raw),'physical_pages':pages,
        'padding_comment_bytes_per_page':padding_bytes,'answer_page':target,'question':QUESTION,'human_review':None,
        'authorship':'Original agent-authored development fixture, not a real source or independent human gold.',
        'scope':'Text-page/file transport validation; uncompressed comments account for most bytes; no claim about images/maps/tables.'}
    destination.with_suffix('.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return manifest


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--pages',type=int,default=100);p.add_argument('--padding-bytes',type=int,default=90000)
    a=p.parse_args();print(json.dumps(build(a.out,a.pages,a.padding_bytes),ensure_ascii=False,indent=2))
