/* Browser storage contains only opaque session/action IDs and a revision, never text. */
const $=id=>document.getElementById(id);
const sessionKey='horingsklar-session-v1';
let session,examples=[],active=null,saved=null,pollTimer=null,draftTimer=null,recovering=false,modelRequest=0;
function remember(){sessionStorage.setItem(sessionKey,JSON.stringify(session));}
async function api(path,options={}){
  const r=await fetch(path,{...options,headers:{'X-Horingsklar-Token':TOKEN,'X-Horingsklar-Session':session.id,'Content-Type':'application/json',...(options.headers||{})}});
  const data=(r.headers.get('content-type')||'').includes('application/json')?await r.json():await r.text();
  if(!r.ok){const error=Error(data.error||'Den lokale forespørselen feilet.');error.status=r.status;throw error;}
  return data;
}
function clearCard(){saved=null;$('card').innerHTML='';$('downloads').classList.add('hidden');$('diagnostics').classList.add('hidden');$('empty').classList.remove('hidden');$('error').classList.add('hidden');}
function busy(value){document.querySelectorAll('.panel input,.panel textarea,.panel select,.panel button').forEach(e=>e.disabled=value);$('progress').classList.toggle('hidden',!value);$('cancel').disabled=!active;}
function showError(message){$('error').textContent=message;$('error').classList.remove('hidden');}
function connectionError(error){
  $('reconnect').classList.remove('hidden');
  showError(error.status===403?'Appen kan ha startet på nytt. Oppdater siden for å koble til igjen. Ingen ny analyse er sendt.':'Mistet forbindelsen til appen. Koble til igjen for å hente status; ingen analyse sendes automatisk. '+error.message);
}
function kindFields(){
  $('realFields').classList.toggle('hidden',$('kind').value!=='REAL_EXCERPT');
  $('syntheticBox').classList.toggle('hidden',$('kind').value!=='SYNTHETIC');
  $('characters').textContent=$('text').value.length+' / 20 000';
}
function form(){
  const review={};document.querySelectorAll('[data-review]').forEach(x=>review[x.dataset.review]=x.checked);
  return {text:$('text').value,title:$('title').value||'Høring',kind:$('kind').value,synthetic_confirm:$('syntheticConfirm').checked,mode:$('mode').value,url:$('sourceUrl').value,publisher:$('publisher').value,captured_on:$('kind').value==='REAL_EXCERPT'?$('captured').value:null,terms_url:$('termsUrl').value,rights_basis:$('rightsBasis').value,reviewer_code:$('reviewer').value,reviewed_on:$('reviewed').value,review};
}
function restoreForm(value,example){
  const fields={text:'text',title:'title',kind:'kind',mode:'mode',sourceUrl:'url',publisher:'publisher',captured:'captured_on',termsUrl:'terms_url',rightsBasis:'rights_basis',reviewer:'reviewer_code',reviewed:'reviewed_on'};
  for(const [id,key] of Object.entries(fields))$(id).value=value[key]||'';
  $('syntheticConfirm').checked=value.synthetic_confirm===true;
  document.querySelectorAll('[data-review]').forEach(x=>x.checked=value.review?.[x.dataset.review]===true);
  $('example').value=example||'';kindFields();
}
async function saveDraft(){
  clearTimeout(draftTimer);
  return api('/api/session',{method:'POST',body:JSON.stringify({revision:session.revision,form:form(),example:$('example').value})});
}
function edited(){
  clearCard();session.revision++;session.pending=null;remember();
  clearTimeout(draftTimer);draftTimer=setTimeout(()=>saveDraft().catch(connectionError),150);
}
function changed(e){
  if(active||recovering)return;
  if(e.target.id==='text')$('syntheticConfirm').checked=false;
  kindFields();edited();
}
document.querySelectorAll('.panel input,.panel textarea,.panel select').forEach(e=>e.addEventListener('input',changed));
$('kind').addEventListener('change',kindFields);
$('example').addEventListener('change',()=>{
  if(active||recovering)return;
  const x=examples.find(x=>x.id===$('example').value);if(!x)return;
  restoreForm({...x,kind:'SYNTHETIC',synthetic_confirm:true,mode:$('mode').value},x.id);edited();
});
async function refreshModel(){
  const request=++modelRequest;
  try{
    const model=await api('/api/model');
    if(request!==modelRequest)return;
    const wording=model.state==='loaded'?'lastet og klar':model.state==='loading'?'lastes nå':'lastes ved neste analyse';
    $('modelName').textContent=model.name+' · '+wording+(model.development?' · utviklingsmodus':'');
    $('modelName').dataset.state=model.state;
  }catch{
    if(request!==modelRequest)return;
    $('modelName').textContent='Modellstatus utilgjengelig · ingen kontakt med appen';
    $('modelName').dataset.state='unavailable';
  }
}
function present(job){
  $('progressMessage').textContent=job.message;$('elapsed').textContent=job.elapsed.toFixed(1)+' sekunder';
  if(job.status==='running'){active=job.id;busy(true);return;}
  active=null;busy(false);
  $('diagnosticText').textContent=JSON.stringify(job.metadata||{status:job.status},null,2);$('diagnostics').classList.remove('hidden');
  if(job.status==='saved'){
    $('empty').classList.add('hidden');$('card').innerHTML=job.card_html;saved=job.id;$('downloads').classList.remove('hidden');
  }else showError(job.message);
}
async function poll(){
  clearTimeout(pollTimer);if(!active)return;
  const id=active,revision=session.revision;
  try{
    const job=await api('/api/jobs/'+id);
    if(revision!==session.revision||active!==id)return;
    present(job);await refreshModel();
    if(active)pollTimer=setTimeout(poll,400);
  }catch(error){connectionError(error);await refreshModel();}
}
async function recover(){
  if(recovering)return;recovering=true;clearTimeout(pollTimer);clearTimeout(draftTimer);busy(true);
  try{
    const state=await api('/api/session');
    clearCard();$('reconnect').classList.add('hidden');
    const restarted=session.instance&&session.instance!==state.instance;
    session.instance=state.instance;
    if(restarted||state.revision<session.revision){
      // An edit not acknowledged before refresh must never reveal an old card.
      const uncertain=session.pending&&!restarted;
      active=null;busy(uncertain);
      if(restarted){session.revision=state.revision;session.pending=null;restoreForm({kind:'SYNTHETIC',mode:'model'},'');}
      remember();
      showError(restarted?'Appen er startet på nytt. Forrige analyse og tekst kan ikke gjenopprettes fra denne økten. Ingen ny analyse er sendt.':'Siste endring ble ikke bevart i appens minne. Det gamle kortet er skjult. Legg inn teksten på nytt; ingen analyse er sendt.');
      if(uncertain)$('reconnect').classList.remove('hidden');
      return;
    }
    session.revision=state.revision;remember();
    if(state.form)restoreForm(state.form,state.example);
    if(session.pending&&!state.job){
      busy(true);$('reconnect').classList.remove('hidden');
      showError('Sending av analysen er ikke bekreftet. Hent status igjen før du fortsetter. Ingen ny forespørsel sendes.');return;
    }
    session.pending=null;remember();
    if(state.job){present(state.job);if(active)pollTimer=setTimeout(poll,0);}
    else{active=null;busy(false);}
  }catch(error){connectionError(error);}
  finally{recovering=false;await refreshModel();}
}
$('analyse').onclick=async()=>{
  if(active||recovering||session.pending)return;
  if(!$('text').value.trim())return showError('Legg inn en høringstekst først.');
  clearCard();session.revision++;remember();busy(true);$('progressMessage').textContent='Klargjør analysen …';
  try{
    await saveDraft(); // Acknowledged revision clears any previous job association.
    session.pending=crypto.randomUUID();remember();
    const job=await api('/api/analyse',{method:'POST',body:JSON.stringify({action_id:session.pending,revision:session.revision,example:$('example').value,form:form()})});
    session.pending=null;remember();present(job);await refreshModel();if(active)poll();
  }catch(error){
    // Unknown delivery is recovered by GET, never by retrying this POST.
    if(error.status===400||error.status===409){session.pending=null;remember();}
    if(!session.pending)busy(false);
    connectionError(error);await refreshModel();
  }
};
$('cancel').onclick=async()=>{
  if(!active)return;$('cancel').disabled=true;
  try{await api('/api/cancel/'+active,{method:'POST',body:'{}'});$('progressMessage').textContent='Avbryter og stopper eget modellarbeid …';}
  catch(error){connectionError(error);}
  finally{await refreshModel();}
};
$('reconnect').onclick=recover;
async function download(kind,filename){
  if(!saved)return;
  try{
    const data=await api('/api/jobs/'+saved+'/'+kind),content=typeof data==='string'?data:JSON.stringify(data,null,2);
    const u=URL.createObjectURL(new Blob([content],{type:kind==='json'?'application/json':'text/markdown;charset=utf-8'}));
    const a=document.createElement('a');a.href=u;a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(u),1000);
  }catch(error){connectionError(error);}
}
$('downloadMd').onclick=()=>download('markdown','horingsklar-kontrollutkast.md');
$('downloadJson').onclick=()=>download('json','horingsklar-resultat.json');
window.addEventListener('online',recover);
window.addEventListener('focus',()=>{refreshModel();if(!$('reconnect').classList.contains('hidden'))recover();});
setInterval(()=>{if(!document.hidden)refreshModel();},3000);
(async()=>{
  busy(true);
  try{
    session=JSON.parse(sessionStorage.getItem(sessionKey)||'null');
    if(!session||typeof session.id!=='string'||!Number.isSafeInteger(session.revision))session={id:crypto.randomUUID(),revision:0,instance:null,pending:null};
    remember();
  }catch(error){showError('Nettleseren må tillate øktlagring av en tilfeldig nøkkel. '+error.message);return;}
  try{
    examples=await api('/api/examples');
    for(const x of examples){const option=document.createElement('option');option.value=x.id;option.textContent=x.title;$('example').append(option);}
    await recover();
  }catch(error){connectionError(error);await refreshModel();}
})();
