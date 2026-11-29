"""Original agent-authored development fixture, not a real notice or human gold."""
from io import BytesIO
import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from pypdf import PdfReader,PdfWriter
from horingsklar.common import sha


def build(destination):
    buffer=BytesIO();c=canvas.Canvas(buffer,pagesize=A4,invariant=1)
    c.setTitle('Original syntetisk bibliotekplan');c.setAuthor('')
    pages=[('Syntetisk bibliotekplan','i',[
        'Dette er original, agentforfattet syntetisk utviklingstekst.',
        'Dokumentet beskriver et oppdiktet leserom og et verksted.',
        'Ingen virkelig høring eller faktiske personer er beskrevet.',
        'Det er ikke en menneskelig gjennomgått kilde eller en fasit.']),
        ('Forslaget ved biblioteket','1',[
        'Planen foreslår et nytt leserom på 120 kvadratmeter ved biblioteket.',
        'Formålet er å gi et roligere sted for lesing og selvstendig arbeid.',
        'Arealet gjelder leserommet, ikke resten av biblioteket.']),
        ('Vilkår for verkstedet','2',[
        'Verkstedet kan bare brukes etter forhåndsbestilling.',
        'Det er ikke adgang til drop-in.',
        'Personer under 16 år kan delta bare sammen med en voksen.',
        'Disse vilkårene gjelder verkstedet, ikke leserommet.'])]
    for heading,label,lines in pages:
        c.setFont('Helvetica-Bold',19);c.drawString(48,780,heading)
        c.setFont('Helvetica',12);y=730
        for line in lines:c.drawString(48,y,line);y-=32
        c.setFont('Helvetica',10);c.drawString(48,48,'Syntetisk utviklingsdokument');c.drawRightString(545,48,label);c.showPage()
    c.save();writer=PdfWriter();writer.append(PdfReader(BytesIO(buffer.getvalue())))
    writer.set_page_label(0,0,prefix='i');writer.set_page_label(1,2,style='/D',start=1)
    destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open('wb') as f:writer.write(f)
    manifest={'schema_version':1,'kind':'original_project_synthetic','file':destination.name,'sha256':sha(destination.read_bytes()),
        'authorship':'Agent-authored original synthetic development fixture; no real/private source; not human gold.',
        'human_review':None,'physical_pages':3,'printed_page_labels':['i','1','2']}
    destination.with_suffix('.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':build(Path('examples/pdf/synthetic-library.pdf'))
