/* Separate document-answer UI. No source text/questions in browser storage. */
(()=>{
 const el=id=>document.getElementById(id),key='horingsklar-pdf-v1';
 let doc=null,prepared=null,job=null,pending=null,hiddenJob=null,saved=null,timer=null,working=false,instance=null,readingFile=false,questionRevision=0,limits=null;
 function sessionId(){return JSON.parse(sessionStorage.getItem('horingsklar-session-v1')||'null')?.id;}
 function remember(){sessionStorage.setItem(key,JSON.stringify({session:sessionId(),pending,hiddenJob,instance}));}
 function node(tag,text,parent){const n=document.createElement(tag);if(text!==null)n.textContent=text;if(parent)parent.append(n);return n;}
 function link(text,url,parent){const a=node('a',text,parent);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;}
 function diagnosticText(value){
  if(value?.version!==1||!Array.isArray(value.items))return '';
  const categories={email_pattern:'E-postmønster',telephone_or_identifier:'Telefon- eller identifikatornummer',contact_credit_keyword:'Kontakt- eller krediteringsord'};
  const locations={filename:'Filnavn',question:'Spørsmålet',answer_point:'Svarpunktet',review_fields:'Opplysninger om gjennomgangen',other_input:'Andre inndata'};
  const fields={Title:'Tittel',Author:'Forfatter',Subject:'Emne',Keywords:'Nøkkelord',Creator:'Opprettet med',Producer:'PDF-produsent',CreationDate:'Opprettelsesdato',ModDate:'Endringsdato',Trapped:'Trapped',Order:'Order',Other:'Annet metadatafelt'};
  const lines=[];let local=false;
  for(const row of value.items.slice(0,12)){
   if(!Object.hasOwn(categories,row?.category)||!Number.isInteger(row.count)||row.count<1)continue;
   let location=Object.hasOwn(locations,row.location)?locations[row.location]:null;
   if(row.location==='pdf_page'||row.location==='page_label'){
    if(!Number.isInteger(row.page)||row.page<1||row.page>(limits?.max_pages||0))continue;
    location=(row.location==='page_label'?'Sidemerke på PDF-side ':'PDF-side ')+row.page;local=true;
   }else if(row.location==='document_metadata'){location='Dokumentmetadata · '+(Object.hasOwn(fields,row.field)?fields[row.field]:fields.Other);local=true;}
   else if(row.location==='filename')local=true;
   if(location)lines.push(location+': '+categories[row.category]+' ('+Math.min(row.count,99)+' treff).');
  }
  if(!lines.length)return '';
  if(value.truncated===true||value.items.length>12)lines.push('Visningen er avgrenset; flere treff kan finnes.');
  if(local)lines.push('Kontroller originalfilen lokalt. En avvist PDF er ikke gjort tilgjengelig i appens PDF-viser.');
  return ' '+lines.join(' ');
 }
 function error(text,diagnostics){el('pdfError').textContent=text+diagnosticText(diagnostics);el('pdfError').classList.remove('hidden');}
 function clearAnswer(){saved=null;el('pdfAnswer').replaceChildren();el('pdfDownload').classList.add('hidden');}
 function busy(value){working=value;for(const id of ['pdfExample','pdfFile','pdfIsExcerpt','pdfCoverage','pdfOriginalPages','pdfReviewed','pdfUpload','pdfConfirm','pdfQuestion'])el(id).disabled=value||!limits;
  for(const starter of document.querySelectorAll('[data-pdf-starter]'))starter.disabled=value||!limits;
  el('pdfAsk').disabled=value||!doc||!limits;el('pdfProgress').classList.toggle('hidden',!value);el('pdfCancel').disabled=!job;}
 function pageLabel(number,label){return 'Side '+number+' i PDF-filen'+(label!==null&&label!==undefined&&String(label)!==''&&String(label)!==String(number)?' · PDF-ens sidemerke: '+label:'');}
 async function api(path,body){
  const response=await fetch(path,{method:body?'POST':'GET',headers:{'X-Horingsklar-Token':TOKEN,'X-Horingsklar-Session':sessionId(),'Content-Type':'application/json'},body:body?JSON.stringify(body):undefined});
  const data=await response.json();if(!response.ok){const error=Error(data.error||'PDF-handlingen feilet.');error.status=response.status;error.code=data.code;error.diagnostics=data.privacy_diagnostics;throw error;}return data;
 }
 function renderPreparation(value){
  if(prepared?.preparation_id!==value?.preparation_id)el('pdfReviewed').checked=false;
  prepared=value;el('pdfPreparation').classList.toggle('hidden',!value);el('pdfUpload').classList.toggle('hidden',!!value);
  if(!value)return;
  el('pdfLocal').open=true;
  el('pdfPreparationInfo').textContent=value.preparation.changed?'Dokumentmetadata er klargjort automatisk. Sideinnholdet er bevart. Kontroller PDF-en før bruk.':'Dokumentmetadata trengte ingen endring. Kontroller PDF-en før bruk.';
  el('pdfPreparedOpen').href=value.viewer_url+'#page=1';
  el('pdfPreparedCoverage').textContent=value.filename+' · '+value.pages.length+' PDF-sider · klargjort lokalt på '+value.elapsed_seconds+' sekunder. Bilder, kart og tabellrelasjoner er ikke tolket. Ingen modell er brukt.';
 }
 function renderDocument(value){
  const same=doc?.id===value?.id;doc=value;el('pdfDocument').classList.toggle('hidden',!doc);el('pdfAsk').disabled=working||!doc||!limits;
  if(!doc)return;
  el('pdfDocumentName').textContent=doc.filename;
  const review=doc.review.human_review,readable=doc.pages.filter(p=>p.readable),missing=doc.pages.filter(p=>!p.readable).map(p=>p.number);
  el('pdfCoverageInfo').textContent=(review?.is_excerpt?'Gjennomgått utdrag: '+review.coverage:doc.review.kind==='original_project_synthetic'?'Original syntetisk utviklings-PDF. Ingen menneskelig kildegjennomgang er påstått.':'Valgt lokal fil med brukerens eksplisitte gjennomgangsbekreftelse.')+
    ` Tekst hentet fra ${readable.length} av ${doc.pages.length} PDF-sider. Bare denne filen er valgt. Bilder, kart og tabellrelasjoner er ikke tolket.`+
    (review?.is_excerpt&&!review.original_pages?' Kobling til opprinnelige PDF-sider er ikke oppgitt.':'');
  const images=doc.pages.filter(p=>p.has_images).map(p=>p.number);
  el('pdfUnreadable').textContent=(missing.length?'Ingen lesbar tekst fra PDF-side '+missing.join(', ')+'. Disse sidene er ikke analysert. ':'')+(images.length?'Bildeinnhold på PDF-side '+images.join(', ')+' er ikke lest.':'');
  el('pdfUnreadable').classList.toggle('hidden',!missing.length&&!images.length);
  el('pdfOpen').href=doc.viewer_url+'#page=1';
  if(!same||!el('pdfPages').children.length){el('pdfPages').replaceChildren();for(const page of doc.pages){const d=node('details',null,el('pdfPages'));node('summary',pageLabel(page.number,page.printed_label),d);
   const documentId=doc.id,documentHash=doc.sha256;let loaded=false,loading=false;
   d.addEventListener('toggle',async()=>{if(!d.open||loaded||loading)return;loading=true;const p=node('p','Henter sideteksten …',d);
    try{const value=await api('/api/pdf/documents/'+documentId+'/pages/'+page.number);if(value.document_id!==documentId||value.document_sha256!==documentHash||value.number!==page.number)throw Error('Siden samsvarer ikke med valgt PDF.');p.remove();node('pre',value.text||'Ingen lesbar tekst.',d);loaded=true;}
    catch(e){p.textContent='Kunne ikke hente sideteksten. Lukk og åpne siden for å prøve igjen. '+e.message;}finally{loading=false;}});
   if(page.original_page)node('p','Oppgitt original PDF-side: '+page.original_page,d);}}
  el('pdfIdentity').textContent=JSON.stringify({sha256:doc.sha256,preparation:doc.preparation,extractor:doc.extractor,extracted_at:doc.extracted_at,review:doc.review},null,2);
 }
 function renderAnswer(value,id){
  if(!value||!doc||value.document_id!==doc.id||hiddenJob===id)return;
  if(saved===id&&el('pdfAnswer').contains(document.activeElement))return;
  clearAnswer();saved=id;el('pdfDownload').classList.remove('hidden');
  node('h3','Svar fra valgt PDF',el('pdfAnswer'));node('p','Spørsmål: '+value.question,el('pdfAnswer'));node('p','Utkast – kontroller svaret mot utdragene. At sitatet finnes på siden, betyr ikke at svaret er riktig eller fullstendig.',el('pdfAnswer')).className='draft';
  if(value.insufficient_support){node('p',value.message,el('pdfAnswer'));
   const help=node('div',null,el('pdfAnswer'));help.className='review-check';
   node('p','Svaret kan likevel finnes andre steder i dokumentet. Prøv et mer avgrenset spørsmål eller ord fra dokumentet, og kontroller teksten som er hentet ut.',help);
   const open=node('button','Se hentet tekst',help);open.type='button';open.className='secondary';open.onclick=()=>{if(!doc)return;el('pdfExtractedText').open=true;el('pdfExtractedHeading').focus();el('pdfExtractedHeading').scrollIntoView({block:'start'});};
  }
  const citations=new Map(value.citations.map(c=>[c.id,c]));
  for(const point of value.points){const p=node('p',point.text,el('pdfAnswer'));for(const id of point.evidence){const c=citations.get(id);const a=node('a',' [Side '+c.page+' i PDF-filen]',p);a.href='#pdf-quote-'+id;a.className='source-link';a.setAttribute('aria-label','Vis støttesitat fra side '+c.page+' i PDF-filen');a.onclick=event=>{event.preventDefault();const q=el('pdf-quote-'+id);q.focus();q.scrollIntoView({block:'start'});};}}
  if(value.citations.length)node('h4','Støttende utdrag',el('pdfAnswer'));
  for(const c of value.citations){const box=node('section',null,el('pdfAnswer'));box.id='pdf-quote-'+c.id;box.className='quote';box.tabIndex=-1;
   node('h4',pageLabel(c.page,c.printed_label),box);
   if(c.original_page)node('p','Oppgitt original PDF-side: '+c.original_page,box);
   link('Åpne side '+c.page+' i PDF-filen',doc.viewer_url+'#page='+c.page,box);node('blockquote',c.quote,box);
   const d=node('details',null,box);node('summary','Tekniske sidebelegg',d);node('pre',JSON.stringify({document_sha256:c.document_sha256,id:c.id,start:c.start,end:c.end},null,2),d);
  }
 }
 async function present(value,deliberate=false){
  if(value.status==='running'){job=value.id;busy(true);el('pdfProgressText').textContent=value.message;el('pdfElapsed').textContent=value.elapsed+' sekunder';return;}
  job=null;busy(false);
  if(value.status==='saved'){
   if(value.kind==='pdf_extract'){const state=await api('/api/pdf/session');renderDocument(state.document);renderPreparation(state.prepared);}
   else {renderAnswer(value.result,value.id);if(deliberate&&saved){el('pdfAnswer').focus();el('pdfAnswer').scrollIntoView({block:'start'});}}
  }else {
   error(value.status==='cancelled'?'PDF-handlingen er avbrutt. Ingen forespørsel gjentas automatisk.':'PDF-handlingen feilet. '+value.message,value.privacy_diagnostics);
   if(value.kind==='pdf_extract'){const state=await api('/api/pdf/session');renderDocument(state.document);renderPreparation(state.prepared);}
  }
 }
 async function poll(){clearTimeout(timer);if(!job)return;try{await present(await api('/api/jobs/'+job),true);if(job)timer=setTimeout(poll,400);}catch(e){error('Mistet forbindelsen. Ingen analyse sendes automatisk. '+e.message);el('pdfReconnect').classList.remove('hidden');}}
 async function recover(){
  if(!sessionId())return;clearTimeout(timer);const revision=questionRevision;
  try{const state=await api('/api/pdf/session');if(instance&&instance!==state.instance){pending=null;hiddenJob=null;job=null;clearAnswer();el('pdfReviewed').checked=false;error('Appen er startet på nytt. Velg PDF-en på nytt. Ingen forespørsel er sendt.');}
   instance=state.instance;remember();renderDocument(state.document);renderPreparation(state.prepared);el('pdfReconnect').classList.add('hidden');
   if(pending&&!state.job){busy(true);error('Sending er ikke bekreftet. Hent PDF-status igjen; ikke send et nytt spørsmål.');el('pdfReconnect').classList.remove('hidden');return;}
   pending=null;if(revision!==questionRevision&&state.job?.kind==='pdf_answer')hiddenJob=state.job.id;remember();if(state.job){await present(state.job);if(job)timer=setTimeout(poll,400);}else busy(false);
  }catch(e){error(e.message,e.diagnostics);el('pdfReconnect').classList.remove('hidden');}
 }
 async function send(path,body){
  if(working||pending)return;clearAnswer();el('pdfError').classList.add('hidden');hiddenJob=null;pending=crypto.randomUUID();remember();busy(true);
  el('pdfProgressText').textContent=path==='/api/pdf/upload'?'Laster opp PDF …':path==='/api/pdf/confirm'?'Kontrollerer gjennomgang og lagrer PDF …':'Finner relevante tekstutdrag …';
  try{const value=await api(path,{...body,action_id:pending});pending=null;remember();await present(value,true);if(job)poll();}
  catch(e){error(e.message,e.diagnostics);if(e.status>=400&&e.status<500){pending=null;job=null;remember();busy(false);if(e.code==='pdf_preparation_expired')await recover();return;}el('pdfReconnect').classList.remove('hidden');await recover();}
 }
 el('pdfExample').onclick=()=>{if(working||pending)return;renderDocument(null);renderPreparation(null);el('pdfQuestion').value='';el('pdfReviewed').checked=false;send('/api/pdf/upload',{synthetic_example:true});};
 el('pdfUpload').onclick=async()=>{
  if(working||pending||readingFile||!limits)return;const file=el('pdfFile').files[0];if(!file)return error('Velg én PDF først.');
  const fixture=limits.synthetic_validation_fixture;
  if(file.size>limits.max_file_bytes)return error('PDF-en kan være høyst '+limits.max_file_bytes.toLocaleString('nb-NO')+' byte. Velg et mindre, gjennomgått utdrag.');
  readingFile=true;busy(true);el('pdfProgressText').textContent='Leser og klargjør PDF-filen …';try{
  const raw=new Uint8Array(await file.arrayBuffer());let binary='';for(let i=0;i<raw.length;i+=8192)binary+=String.fromCharCode(...raw.subarray(i,i+8192));
  let validation=null;
  if(fixture){const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',raw))).map(x=>x.toString(16).padStart(2,'0')).join('');
   if(file.name!==fixture.filename||file.size!==fixture.bytes||hash!==fixture.sha256)throw Error('Valideringsinstansen tillater bare den navngitte, hashbundne syntetiske filen.');
   validation=fixture.id;}
  renderDocument(null);renderPreparation(null);el('pdfReviewed').checked=false;el('pdfQuestion').value='';busy(false);await send('/api/pdf/upload',{filename:file.name,content_b64:btoa(binary),review_confirm:false,synthetic_validation_fixture:validation});
  }catch(e){busy(false);error('Filen kunne ikke leses eller klargjøres. '+e.message);}finally{readingFile=false;}
 };
 el('pdfConfirm').onclick=()=>{
  if(working||pending||!prepared)return;
  if(!el('pdfReviewed').checked)return error('Åpne og gjennomgå den klargjorte PDF-en, og bekreft faktisk gjennomgang.');
  send('/api/pdf/confirm',{preparation_id:prepared.preparation_id,prepared_sha256:prepared.sha256,review_confirm:true,
   is_excerpt:el('pdfIsExcerpt').checked,coverage:el('pdfCoverage').value,original_pages:el('pdfOriginalPages').value});
 };
 el('pdfFile').addEventListener('input',()=>{if(working)return;renderDocument(null);renderPreparation(null);clearAnswer();});
 for(const id of ['pdfFile','pdfIsExcerpt','pdfCoverage','pdfOriginalPages'])el(id).addEventListener('input',()=>el('pdfReviewed').checked=false);
 el('pdfQuestion').addEventListener('input',()=>{if(working)return;questionRevision++;if(saved)hiddenJob=saved;remember();clearAnswer();});
 for(const starter of document.querySelectorAll('[data-pdf-starter]'))starter.onclick=()=>{if(working||pending||readingFile||!limits)return;el('pdfQuestion').value=starter.dataset.pdfStarter;el('pdfQuestion').dispatchEvent(new Event('input',{bubbles:true}));el('pdfQuestion').focus();};
 el('pdfJump').onclick=event=>{event.preventDefault();el('pdfHeading').focus();el('pdfHeading').scrollIntoView({block:'start'});};
 el('pdfAsk').onclick=()=>{if(!doc||working||pending)return;const question=el('pdfQuestion').value.trim();if(!question)return error('Skriv ett spørsmål først.');send('/api/pdf/ask',{document_id:doc.id,question});};
 el('pdfCancel').onclick=async()=>{if(!job)return;el('pdfCancel').disabled=true;try{await api('/api/cancel/'+job,{});}catch(e){error(e.message);}};
 el('pdfReconnect').onclick=()=>limits?recover():configure();
 el('pdfDownload').onclick=async()=>{if(!saved)return;try{const data=await api('/api/jobs/'+saved+'/json'),url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));const a=node('a',null);a.href=url;a.download='horingsklar-pdf-svar.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}catch(e){error(e.message);}};
 window.updateUnreadAttachments=values=>{el('pdfAttachmentLinks').replaceChildren();for(const url of values){if(!/^https:\/\//.test(url))continue;let name=url.split('/').pop();try{name=decodeURIComponent(name)}catch{}const li=node('li',null,el('pdfAttachmentLinks'));link(name+' · ikke lest',url,li);}el('pdfAttachments').classList.toggle('hidden',!values.length);};
 window.addEventListener('online',recover);
 try{const old=JSON.parse(sessionStorage.getItem(key)||'null');if(old?.session===sessionId()){pending=old.pending;hiddenJob=old.hiddenJob;instance=old.instance;}}catch{}
 async function configure(){try{
  limits=await api('/api/pdf/limits');
  el('pdfLimitsHelp').textContent='Velg én lokal tekst-PDF og gjennomgå den klargjorte filen før bruk: maks. '+limits.max_file_bytes.toLocaleString('nb-NO')+' byte ('+(limits.max_file_bytes/1e6)+' MB), '+limits.max_pages+' PDF-sider og '+limits.max_total_chars.toLocaleString('nb-NO')+' teksttegn totalt. Klargjøring og tekstuthenting: inntil '+limits.extraction_seconds+' sekunder. Ingen OCR, karttolking eller tabellresonnering; PDF-tekst behandles lokalt.';
  el('pdfOriginalPages').maxLength=limits.max_mapping_chars;el('pdfQuestion').maxLength=limits.max_question_chars;
  if(limits.synthetic_validation_fixture){node('p','Isolert syntetisk validering: bare '+limits.synthetic_validation_fixture.filename+'. Ingen menneskelig gjennomgang påstås.',el('pdfLocal'));el('pdfUpload').textContent='Les inn syntetisk validerings-PDF';el('pdfReviewed').closest('label').classList.add('hidden');}
  busy(false);await recover();
 }catch(e){limits=null;busy(false);error('Kunne ikke hente PDF-grensene. Ingen fil sendes før grensene er tilgjengelige. '+e.message);el('pdfReconnect').classList.remove('hidden');}}
 busy(false);configure();
})();
