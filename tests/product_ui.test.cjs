// Executes the shipped controller against a small DOM/HTTP double, not a browser.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
const path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../web/app.js'),'utf8');
const example={id:'library',title:'Bibliotekplan',text:'SYNTHETIC bibliotek'};
const clone=x=>JSON.parse(JSON.stringify(x));
const flush=async()=>{for(let i=0;i<30;i++)await Promise.resolve();};

class Server{
  constructor(){this.state={revision:0,form:null,example:'',job:null,instance:'server-one'};this.posts=0;this.fetches=0;this.status='not_loaded';this.lostResponse=false;this.offline=false;}
  async fetch(url,options={}){
    if(this.offline)throw Error('offline');
    const body=options.body?JSON.parse(options.body):null;
    let data;
    if(url==='/api/examples')data=[example];
    else if(url==='/api/model')data={name:'Qwen3',state:this.status,loaded:this.status==='loaded',development:true};
    else if(url==='/api/session'){
      if(body&&body.revision>this.state.revision)this.state={...this.state,...body,job:null};
      data=this.state;
    }else if(url==='/api/fetch'){
      this.fetches++;this.state={...this.state,revision:body.revision,job:null,fetch:{status:'running',message:'Henter kunngjøringen'},form:{input_route:'url',fetch_url:body.url}};data=this.state;
    }else if(url==='/api/cancel-fetch'){this.state.fetch={status:'cancelled',message:'Hentingen er avbrutt.'};data={cancel_requested:true};
    }else if(url==='/api/analyse'){
      this.posts++;this.state={...this.state,revision:body.revision,form:body.form,example:body.example,job:this.job('running')};data=this.state.job;
      if(this.lostResponse){this.lostResponse=false;throw Error('response lost after delivery');}
    }else if(url.startsWith('/api/cancel/')){this.state.job=this.job('cancelled');this.status='not_loaded';data={cancel_requested:true};}
    else if(url==='/api/jobs/job-one')data=this.state.job;
    else if(url.endsWith('/markdown'))data='# Kontrollutkast';
    else if(url.endsWith('/json'))data={result:{draft_only:true}};
    else if(url.includes('/calendar/'))data='BEGIN:VCALENDAR\r\nEND:VCALENDAR\r\n';
    else throw Error('unexpected '+url);
    return {ok:true,status:200,headers:{get:()=>typeof data==='string'?'text/markdown':'application/json'},json:async()=>clone(data),text:async()=>data};
  }
  job(status){return {id:'job-one',status,message:status==='running'?'Modellen tolker høringen lokalt':'Analysen er avbrutt',elapsed:2.5,metadata:{status},card_html:status==='saved'?'<article>Saved library</article>':null};}
}

async function browser(server,storage=new Map()){
  const nodes=new Map(),timers=new Map(),intervals=[],events={};let timer=0;
  function element(id){
    if(!nodes.has(id)){
      const classes=new Set(['downloads','progress','error','diagnostics','realFields','reconnect'].includes(id)?['hidden']:[]);
      nodes.set(id,{id,value:'',checked:false,_disabled:false,get disabled(){return this._disabled;},set disabled(value){this._disabled=value;if(value&&document.activeElement===this)document.activeElement=null;},textContent:'',innerHTML:'',dataset:{},listeners:{},
        attributes:{},setAttribute(k,v){this.attributes[k]=v;},removeAttribute(k){delete this.attributes[k];},getAttribute(k){return this.attributes[k]??null;},
        classList:{add:x=>classes.add(x),remove:x=>classes.delete(x),contains:x=>classes.has(x),toggle:(x,force)=>{if(force??!classes.has(x))classes.add(x);else classes.delete(x);}},
        addEventListener(type,fn){(this.listeners[type]??=[]).push(fn);},append(){},click(){},focus(){this.focused=true;this.focuses=(this.focuses||0)+1;document.activeElement=this;},scrollIntoView(){this.scrolls=(this.scrolls||0)+1;},
        contains(node){while(node){if(node===this)return true;node=node.parentElement;}return false;}});
    }
    return nodes.get(id);
  }
  const panel=['noticeUrl','useUrl','fetchNotice','expandPreview','pasteText','tryExample','editInput','newHearing','example','title','text','kind','syntheticConfirm','sourceUrl','publisher','captured','termsUrl','rightsBasis','reviewer','reviewed','mode','analyse'].map(element);
  element('kind').value='SYNTHETIC';element('mode').value='model';
  const reviews=['privacy','rights','excerpt_boundary','official_source','input_route'].map(k=>{const e=element(k);e.dataset.review=k;panel.push(e);return e;});
  const document={hidden:false,activeElement:null,getElementById:element,createElement:()=>({click(){}}),querySelectorAll:q=>q==='[data-review]'?reviews:q.includes('button')?panel:panel.filter(x=>x.id!=='analyse')};
  const context=vm.createContext({TOKEN:'test',document,sessionStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},
    crypto:{randomUUID:()=> 'opaque-'+Math.random().toString(16).slice(2)},fetch:server.fetch.bind(server),
    window:{addEventListener:(k,fn)=>events[k]=fn},
    setTimeout:(fn,ms)=>{timers.set(++timer,{fn,ms});return timer;},clearTimeout:id=>timers.delete(id),setInterval:fn=>intervals.push(fn),
    Blob:class{},URL:{createObjectURL:()=>'',revokeObjectURL(){}},console});
  vm.runInContext(source,context);await flush();
  return {context,storage,nodes,element,events,intervals,run:code=>vm.runInContext(code,context),
    async select(){element('example').value='library';for(const fn of element('example').listeners.change)fn();await flush();},
    async tick(ms){for(const [id,t] of [...timers])if(t.ms===ms){timers.delete(id);await t.fn();}await flush();}};
}

test('refresh restores running input, progress, cancellation and saved card without POST',async()=>{
  const server=new Server(),first=await browser(server);await first.select();await first.element('analyse').onclick();await flush();
  assert.equal(server.posts,1);
  const refreshed=await browser(server,first.storage);
  assert.equal(refreshed.element('text').value,example.text);
  assert.equal(refreshed.element('mode').value,'model');
  assert.equal(refreshed.element('progressMessage').textContent,'Modellen tolker høringen lokalt');
  assert.equal(refreshed.element('cancel').disabled,false);assert.equal(server.posts,1);
  server.state.job=server.job('saved');server.status='loaded';await refreshed.tick(0);
  assert.match(refreshed.element('card').innerHTML,/Saved library/);assert.equal(refreshed.element('downloads').classList.contains('hidden'),false);
  assert.match(refreshed.element('modelName').textContent,/lastet og klar/);
  const completed=await browser(server,first.storage);assert.match(completed.element('card').innerHTML,/Saved library/);
  await completed.element('downloadMd').onclick();await completed.element('downloadJson').onclick();assert.equal(server.posts,1);
  for(const [key,raw] of first.storage){
    assert.equal(raw.includes(example.text),false);assert.equal(raw.includes(example.title),false);
    assert.deepEqual(Object.keys(JSON.parse(raw)).sort(),key==='horingsklar-session-v1'?['id','instance','pending','revision']:['collapsed','instance','job','session']);
  }
});

test('edits clear old result and an unsent edit cannot restore the old card on refresh',async()=>{
  const server=new Server(),b=await browser(server);await b.select();await b.element('analyse').onclick();await flush();
  server.state.job=server.job('saved');await b.tick(400);
  b.element('text').value='Different edited notice';b.run("changed({target:$('text')})");
  assert.equal(b.element('card').innerHTML,'');assert.equal(b.element('syntheticConfirm').checked,false);
  // Refresh before the scheduled draft save: persisted revision is newer than server.
  const restored=await browser(server,b.storage);
  assert.equal(restored.element('card').innerHTML,'');assert.equal(restored.element('text').value,'');
  assert.match(restored.element('error').textContent,/Siste endring/);assert.equal(server.posts,1);
  const secondRefresh=await browser(server,b.storage);
  assert.equal(secondRefresh.element('card').innerHTML,'');assert.equal(server.posts,1);
});

test('acknowledged edited draft restores mode without an older result',async()=>{
  const server=new Server(),b=await browser(server);await b.select();await b.element('analyse').onclick();await flush();
  server.state.job=server.job('saved');await b.tick(400);
  b.element('text').value='Edited';b.element('mode').value='baseline';b.run("changed({target:$('text')})");await b.tick(150);
  const refreshed=await browser(server,b.storage);
  assert.equal(refreshed.element('text').value,'Edited');assert.equal(refreshed.element('mode').value,'baseline');
  assert.equal(refreshed.element('card').innerHTML,'');assert.equal(server.posts,1);
});

test('lost POST response recovers by GET, and cancellation updates model status',async()=>{
  const server=new Server(),b=await browser(server);await b.select();server.lostResponse=true;
  await b.element('analyse').onclick();await flush();assert.equal(server.posts,1);
  const refreshed=await browser(server,b.storage);
  assert.equal(refreshed.element('cancel').disabled,false);assert.equal(server.posts,1);
  await refreshed.element('cancel').onclick();await refreshed.tick(0);
  assert.match(refreshed.element('error').textContent,/avbrutt/);assert.match(refreshed.element('modelName').textContent,/lastes ved neste analyse/);
  assert.equal(refreshed.element('card').innerHTML,'');assert.equal(server.posts,1);
});

test('connection recovery and server restart never submit another analysis',async()=>{
  const server=new Server(),b=await browser(server);await b.select();await b.element('analyse').onclick();await flush();
  server.offline=true;await b.tick(400);
  assert.equal(b.element('analyse').disabled,true);assert.equal(b.element('modelName').dataset.state,'unavailable');
  server.offline=false;await b.element('reconnect').onclick();assert.equal(server.posts,1);
  server.state={revision:0,form:null,example:'',job:null,instance:'server-two'};
  const refreshed=await browser(server,b.storage);
  assert.match(refreshed.element('error').textContent,/startet på nytt/);assert.equal(refreshed.element('card').innerHTML,'');assert.equal(server.posts,1);
});

test('periodic and focus status checks stop claiming ready after process exit',async()=>{
  const server=new Server(),b=await browser(server);server.status='loaded';b.intervals[0]();await flush();
  assert.match(b.element('modelName').textContent,/lastet og klar/);
  server.status='not_loaded';b.events.focus();await flush();
  assert.match(b.element('modelName').textContent,/lastes ved neste analyse/);assert.equal(server.posts,0);
});

test('unknown delivery with no known job stays blocked instead of enabling a second analysis',async()=>{
  const server=new Server(),b=await browser(server);await b.select();await b.tick(150);
  const record=JSON.parse(b.storage.get('horingsklar-session-v1'));record.pending='unknown-delivery';
  b.storage.set('horingsklar-session-v1',JSON.stringify(record));
  const refreshed=await browser(server,b.storage);
  assert.equal(refreshed.element('analyse').disabled,true);
  assert.match(refreshed.element('error').textContent,/ikke bekreftet/);
  await refreshed.element('analyse').onclick();assert.equal(server.posts,0);
});

test('failure refreshes loaded state and a late older status response is ignored',async()=>{
  const server=new Server(),b=await browser(server);await b.select();await b.element('analyse').onclick();await flush();
  server.status='loaded';await b.run('refreshModel()');
  server.status='not_loaded';server.state.job=server.job('failed');await b.tick(400);
  assert.match(b.element('modelName').textContent,/lastes ved neste analyse/);
  let release;const original=b.context.fetch;
  b.context.fetch=(url,options)=>url==='/api/model'?new Promise(resolve=>release=resolve):original(url,options);
  const old=b.run('refreshModel()');b.context.fetch=original;await b.run('refreshModel()');
  release({ok:true,headers:{get:()=> 'application/json'},json:async()=>({name:'Qwen3',state:'loaded'})});await old;
  assert.match(b.element('modelName').textContent,/lastes ved neste analyse/);assert.equal(server.posts,1);
});

test('URL flow uses a single explicit confirmation action and invalidates it on edits',async()=>{
  const server=new Server(),b=await browser(server);
  assert.equal(b.element('fetchNotice').classList.contains('hidden'),false);
  assert.equal(b.element('analyse').classList.contains('hidden'),true);
  b.element('noticeUrl').value='https://innlandetfylke.no/politikk/horinger/test.aspx';
  await b.element('fetchNotice').onclick();assert.equal(server.fetches,1);assert.equal(server.posts,0);
  assert.equal(b.element('empty').classList.contains('hidden'),true);assert.equal(b.element('step-fetch').getAttribute('aria-current'),'step');
  const refreshed=await browser(server,b.storage);
  server.state.fetch={status:'saved'};server.state.form={input_route:'url',preview_id:'preview-one',kind:'OFFICIAL_URL',
    title:'Offisiell test',text:'Et gjennomgått utdrag\n\nNy paragraf.',mode:'model',fetch_url:b.element('noticeUrl').value,
    source_details:{publisher:'Innlandet fylkeskommune',source_url:b.element('noticeUrl').value,retrieved_at:'2026-11-13T12:00:00Z',preprocessing:{excluded_blocks:2,email_addresses:1}}};
  await refreshed.tick(400);assert.equal(refreshed.element('text').value,'Et gjennomgått utdrag\n\nNy paragraf.');
  assert.equal(refreshed.element('fetchNotice').classList.contains('hidden'),true);
  assert.equal(refreshed.element('analyse').textContent,'Bekreft og lag oversikt');
  assert.match(refreshed.element('sourceMeta').textContent,/Utelatte tekstblokker: 2/);
  assert.equal(refreshed.run('previewConfirmed'),false);assert.equal(server.posts,0);
  await refreshed.element('analyse').onclick();await flush();assert.equal(server.posts,1);
  assert.equal(server.state.form.privacy_confirm,true);assert.equal(server.state.form.confirmed_revision,server.state.revision);
  assert.equal(server.state.form.confirmation_action,'confirm_preview_and_analyse');
  server.state.job=server.job('saved');await refreshed.tick(400);
  refreshed.element('text').value='Endret utdrag';refreshed.run("changed({target:$('text')})");await refreshed.tick(150);
  assert.equal(server.state.form.privacy_confirm,false);assert.equal(server.state.form.confirmed_revision,null);
  assert.equal(refreshed.element('card').innerHTML,'');assert.equal(server.posts,1);
  refreshed.element('noticeUrl').value='https://innlandetfylke.no/changed';refreshed.run("changed({target:$('noticeUrl')})");
  assert.equal(refreshed.run('previewId'),null);assert.equal(refreshed.element('text').value,'');
  assert.equal(refreshed.element('analyse').classList.contains('hidden'),true);
});

test('restart resets an old confirmed URL preview without restoring confirmation',async()=>{
  const server=new Server(),b=await browser(server);
  server.state={...server.state,revision:2,form:{input_route:'url',preview_id:'old-preview',kind:'OFFICIAL_URL',
    text:'Old preview',privacy_confirm:true,confirmed_revision:2,mode:'model'}};
  await b.run('recover()');assert.equal(b.run('previewConfirmed'),false);
  server.state={revision:0,form:null,example:'',job:null,instance:'server-two'};await b.run('recover()');
  assert.equal(b.run('inputRoute'),'url');assert.equal(b.run('previewId'),null);assert.equal(b.run('confirmedRevision'),null);
  assert.equal(b.element('text').value,'');assert.equal(b.element('analyse').classList.contains('hidden'),true);
  await b.element('analyse').onclick();assert.equal(server.posts,0);assert.equal(server.fetches,0);
});

test('fetch cancellation, full-width preview and actual backend step state do not generate',async()=>{
  const server=new Server(),b=await browser(server);b.element('noticeUrl').value='https://innlandetfylke.no/test';
  await b.element('fetchNotice').onclick();assert.equal(b.element('cancel').disabled,false);
  await b.element('cancel').onclick();assert.match(b.element('error').textContent,/avbrutt/);assert.equal(server.posts,0);
  b.element('expandPreview').onclick();assert.equal(b.element('layout').classList.contains('preview-wide'),true);
  assert.equal(b.element('expandPreview').getAttribute('aria-expanded'),'true');
  server.state.job={...server.job('running'),stage:'summary'};await b.run('present('+JSON.stringify(server.state.job)+')');
  assert.equal(b.element('step-summary').getAttribute('aria-current'),'step');assert.equal(b.element('empty').classList.contains('hidden'),true);
});

test('numbered source activation opens ancestor details and focuses the exact quotation',async()=>{
  const server=new Server(),b=await browser(server);let focused=false,scrolled=false,prevented=false;
  const source=b.element('quote-one'),outer={tagName:'DETAILS',open:false,parentElement:null};
  source.parentElement={tagName:'SECTION',parentElement:outer};source.focus=()=>focused=true;source.scrollIntoView=()=>scrolled=true;
  const target={closest:q=>q==='[data-source]'?{dataset:{source:'quote-one'}}:null};
  b.element('card').listeners.click[0]({target,preventDefault:()=>prevented=true});
  assert.equal(outer.open,true);assert.equal(focused,true);assert.equal(scrolled,true);assert.equal(prevented,true);assert.equal(server.posts,0);
});

test('calendar download and display refresh are GET-only',async()=>{
  const server=new Server(),b=await browser(server);await b.select();await b.element('analyse').onclick();await flush();
  server.state.job=server.job('saved');await b.tick(400);const count=server.posts;
  await b.run("download('calendar/deadline','deadline.ics')");b.intervals[1]();await flush();
  assert.equal(server.posts,count);assert.match(b.element('card').innerHTML,/Saved library/);
});

for(const route of ['synthetic example','manual text'])test(route+' returns to URL, survives refresh and explicitly fetches a fresh preview',async()=>{
  const server=new Server();let b=await browser(server);
  if(route==='synthetic example')await b.select();
  else{b.element('pasteText').onclick();b.element('text').value='Old manually pasted text';b.run("changed({target:$('text')})");}
  await b.tick(150);b=await browser(server,b.storage);
  assert.equal(b.run('inputRoute'),'manual');assert.equal(b.element('useUrl').classList.contains('hidden'),false);
  assert.equal(b.element('fetchNotice').classList.contains('hidden'),true);
  // Simulate a previously displayed result and incompatible preview/confirmation.
  b.run("saved='old-result';previewId='old-preview';sourceDetails={publisher:'Old source'};previewConfirmed=true;confirmedRevision=session.revision");
  b.element('card').innerHTML='Old result';b.element('noticeUrl').value='https://innlandetfylke.no/politikk/horinger/test.aspx';
  const oldRevision=b.run('session.revision');b.element('useUrl').onclick();
  assert.equal(b.run('session.revision'),oldRevision+1);assert.equal(b.element('noticeUrl').focused,true);
  assert.equal(b.run('inputRoute'),'url');assert.equal(b.run('previewId'),null);assert.equal(b.run('sourceDetails'),null);
  assert.equal(b.run('previewConfirmed'),false);assert.equal(b.run('confirmedRevision'),null);
  assert.equal(b.element('text').value,'');assert.equal(b.element('title').value,'');assert.equal(b.element('example').value,'');
  assert.equal(b.element('syntheticConfirm').checked,false);assert.equal(b.element('card').innerHTML,'');
  assert.equal(b.element('fetchNotice').classList.contains('hidden'),false);assert.equal(b.element('analyse').classList.contains('hidden'),true);
  assert.equal(server.fetches,0);assert.equal(server.posts,0);
  await b.tick(150);b=await browser(server,b.storage);
  assert.equal(b.run('inputRoute'),'url');assert.equal(b.element('text').value,'');assert.equal(b.run('previewConfirmed'),false);
  assert.equal(b.element('fetchNotice').classList.contains('hidden'),false);
  await b.element('fetchNotice').onclick();assert.equal(server.fetches,1);assert.equal(server.posts,0);
  server.state.fetch={status:'saved'};server.state.form={input_route:'url',preview_id:'fresh-preview',kind:'OFFICIAL_URL',
    title:'Fetched title',text:'Fresh fetched paragraphs\n\nWith qualifications.',fetch_url:b.element('noticeUrl').value,mode:'model',privacy_confirm:false,confirmed_revision:null};
  await b.tick(400);
  assert.equal(b.run('previewId'),'fresh-preview');assert.equal(b.element('text').value,server.state.form.text);
  assert.equal(b.element('fetchNotice').classList.contains('hidden'),true);assert.equal(b.element('analyse').classList.contains('hidden'),false);
  b=await browser(server,b.storage);assert.equal(b.run('previewConfirmed'),false);assert.equal(b.run('confirmedRevision'),null);
  assert.equal(b.element('text').value,server.state.form.text);assert.equal(server.posts,0);assert.equal(server.fetches,1);
});

test('input route controls preserve active, fetching, recovery, busy and unknown-delivery guards',async()=>{
  const b=await browser(new Server());
  for(const guard of ['active','fetching','recovering','busyState','session.pending']){
    b.run("restoreForm({input_route:'manual',text:'Keep this draft',kind:'REAL_EXCERPT',mode:'model'},'')");
    const revision=b.run('session.revision');b.run(guard+"='blocked'");
    b.element('useUrl').onclick();assert.equal(b.run('inputRoute'),'manual');assert.equal(b.element('text').value,'Keep this draft');
    b.run("restoreForm({input_route:'url',text:'Keep this preview',preview_id:'keep',mode:'model'},'')");
    b.element('pasteText').onclick();await b.select();
    assert.equal(b.run('inputRoute'),'url');assert.equal(b.run('previewId'),'keep');assert.equal(b.run('session.revision'),revision);
    b.run(guard+'=null');
  }
});

test('visible example control only opens selection; preview wording handles zero, singular and plural',async()=>{
  const server=new Server(),b=await browser(server);b.element('tryExample').onclick();
  assert.equal(b.element('secondary').open,true);assert.equal(b.element('example').focused,true);assert.equal(server.posts,0);assert.equal(server.fetches,0);
  for(const [count,wording] of [[0,'Ingen e-postadresser skjult'],[1,'1 e-postadresse skjult'],[2,'2 e-postadresser skjult']]){
    b.run(`restoreForm({input_route:'url',preview_id:'p',text:'ABC',source_details:{source_url:'https://innlandetfylke.no/test',preprocessing:{email_addresses:${count},excluded_blocks:0}}},'')`);
    assert.equal(b.element('previewArea').classList.contains('hidden'),false);
    assert.equal(b.element('redactionInfo').textContent,'Hentet fra innlandetfylke.no · 3 tegn · '+wording);
    assert.equal(b.element('characters').textContent,'3 av 20 000 tegn');assert.equal(b.element('layout').classList.contains('preview-wide'),false);
  }
  assert.equal(server.posts,0);assert.equal(server.fetches,0);
});

test('completion collapses and focuses once; reopening, passive GETs and refresh do not repeat it',async()=>{
  const server=new Server();let b=await browser(server);await b.select();await b.element('analyse').onclick();await flush();
  server.state.job=server.job('saved');await b.tick(400);
  assert.equal(b.element('inputEditor').classList.contains('hidden'),true);
  assert.equal(b.element('resultHeading').focuses,1);assert.equal(b.element('resultHeading').scrolls,1);
  b=await browser(server,b.storage);assert.equal(b.element('inputEditor').classList.contains('hidden'),true);assert.equal(b.element('resultHeading').focuses,undefined);
  b.element('editInput').onclick();assert.equal(b.element('text').value,example.text);assert.equal(b.element('inputEditor').classList.contains('hidden'),false);
  const focused=b.context.document.activeElement;
  await b.run('present('+JSON.stringify(server.state.job)+')');await b.run('refreshSavedCard()');await b.run('recover()');
  assert.equal(b.element('inputEditor').classList.contains('hidden'),false);assert.equal(b.context.document.activeElement,focused);
  assert.equal(b.element('resultHeading').focuses,undefined);
  b=await browser(server,b.storage);assert.equal(b.element('inputEditor').classList.contains('hidden'),false);assert.equal(b.element('resultHeading').focuses,undefined);
  b.element('newHearing').onclick();await b.tick(150);
  assert.equal(b.element('text').value,'');assert.equal(b.run('previewConfirmed'),false);assert.equal(b.run('previewId'),null);
  assert.equal(b.element('card').innerHTML,'');assert.equal(b.element('fetchNotice').classList.contains('hidden'),false);assert.equal(b.element('noticeUrl').focused,true);
  assert.equal(server.posts,1);assert.equal(server.fetches,0);assert.equal(server.state.form.input_route,'url');
});

test('a fast saved response completes once and actual edits invalidate the result after reopening',async()=>{
  const server=new Server(),fetch=server.fetch.bind(server);
  server.fetch=async(url,options)=>{const r=await fetch(url,options);if(url==='/api/analyse'){server.state.job=server.job('saved');return {...r,json:async()=>clone(server.state.job)};}return r;};
  const b=await browser(server);await b.select();await b.element('analyse').onclick();await flush();
  assert.equal(b.element('resultHeading').focuses,1);b.element('editInput').onclick();
  b.element('text').value+=' edited';b.run("changed({target:$('text')})");await b.tick(150);
  assert.equal(b.element('card').innerHTML,'');assert.equal(b.run('previewConfirmed'),false);assert.equal(server.state.job,null);assert.equal(server.posts,1);
});

test('an edit during passive recovery keeps focus and cannot be overwritten by the older response',async()=>{
  const server=new Server(),b=await browser(server);await b.select();await b.element('analyse').onclick();await flush();
  server.state.job=server.job('saved');await b.tick(400);b.element('editInput').onclick();
  const original=b.context.fetch;let release;
  b.context.fetch=(url,options)=>url==='/api/session'&&!options?.method?new Promise(resolve=>release=()=>original(url,options).then(resolve)):original(url,options);
  const recovery=b.run('recover()');await flush();
  b.element('text').value='Edited while recovering';b.run("changed({target:$('text')})");
  release();await recovery;await b.tick(150);
  assert.equal(b.context.document.activeElement,b.element('text'));assert.equal(b.element('text').value,'Edited while recovering');
  assert.equal(b.element('card').innerHTML,'');assert.equal(server.state.form.text,'Edited while recovering');assert.equal(server.posts,1);
});
