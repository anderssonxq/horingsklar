// Shipped PDF controller with an original DOM/HTTP double, never a model.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const source=fs.readFileSync(path.join(__dirname,'../web/pdf.js'),'utf8');
const html=fs.readFileSync(path.join(__dirname,'../web/index.html'),'utf8');
const clone=x=>JSON.parse(JSON.stringify(x));
const flush=async()=>{for(let n=0;n<50;n++)await Promise.resolve();};
const doc={id:'synthetic',sha256:'fixture-hash',filename:'Original synthetic control.pdf',viewer_url:'/pdf/fixture/document.pdf',
  review:{kind:'original_project_synthetic',human_review:null},pages:[{number:1,printed_label:null,readable:true},{number:2,printed_label:'i',readable:true},{number:3,printed_label:'3',readable:true}]};
const result={document_id:doc.id,document_sha256:doc.sha256,question:'Original synthetic question?',insufficient_support:false,message:null,
  points:[{text:'Heading remains. A room, not the whole building.',evidence:['p2']}],
  citations:[{id:'p2',page:2,printed_label:'i',quote:'Original exact quotation. Not the whole building.',start:1,end:56,document_sha256:doc.sha256}]};
const job=r=>({id:'saved-one',kind:'pdf_answer',status:'saved',result:clone(r)});
class Server{
 constructor(r=result){this.state={instance:'one',document:clone(doc),prepared:null,job:job(r)};this.routes=[];}
 async fetch(url,options={}){
  this.routes.push([options.method||'GET',url]);let data;
  if(url==='/api/pdf/limits')data={max_file_bytes:20000000,max_pages:200,max_total_chars:1000000,max_question_chars:600,max_mapping_chars:1000,extraction_seconds:60};
  else if(url==='/api/pdf/session')data=this.state;
  else if(url==='/api/jobs/saved-one/json')data={result:clone(this.state.job.result)};
  else if(url.startsWith('/api/pdf/documents/'))data={document_id:doc.id,document_sha256:doc.sha256,number:2,text:'Current document page text'};
  else throw Error('Unexpected route: '+url);
  return {ok:true,json:async()=>clone(data)};
 }
}
async function browser(server,storage=new Map([['horingsklar-session-v1',JSON.stringify({id:'session'})]])){
 let document;const named=new Map(),all=[],starters=[];
 class Element{
  constructor(tag){this.tagName=tag;this.children=[];this.listeners={};this.dataset={};this.attributes={};this._text='';this.value='';this.disabled=false;this.checked=false;
   const classes=new Set();this.classList={add:x=>classes.add(x),remove:x=>classes.delete(x),contains:x=>classes.has(x),toggle:(x,f)=>{if(f??!classes.has(x))classes.add(x);else classes.delete(x);}};all.push(this);}
  set textContent(v){this._text=v;this.children=[];}get textContent(){return this._text+this.children.map(c=>c.textContent).join('');}
  append(n){this.children.push(n);n.parent=this;}replaceChildren(){this._text='';this.children=[];}
  contains(n){return this===n||this.children.some(c=>c.contains(n));}
  addEventListener(t,f){(this.listeners[t]??=[]).push(f);}dispatchEvent(e){for(const f of this.listeners[e.type]||[])f(e);}
  setAttribute(k,v){this.attributes[k]=v;}focus(){document.activeElement=this;}scrollIntoView(){this.scrolled=true;}
  remove(){this.parent.children=this.parent.children.filter(c=>c!==this);}click(){this.onclick?.({preventDefault(){}});}
 }
 const el=id=>named.get(id)||all.find(e=>e.id===id)||(()=>{const e=new Element('div');e.id=id;named.set(id,e);return e;})();
 for(const m of html.matchAll(/data-pdf-starter="([^"]+)"/g)){const b=new Element('button');b.dataset.pdfStarter=m[1];starters.push(b);}
 document={activeElement:null,getElementById:el,querySelectorAll:()=>starters,createElement:tag=>new Element(tag)};
 const events={};const sandbox={TOKEN:'test',document,sessionStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},
  fetch:server.fetch.bind(server),crypto:{randomUUID:()=> 'action'},window:{addEventListener:(k,f)=>events[k]=f},
  Event:class{constructor(type){this.type=type;}},setTimeout:()=>1,clearTimeout(){},Blob:class{},URL:{createObjectURL:()=> 'blob:fixture',revokeObjectURL(){}},console};
 vm.runInNewContext(source,sandbox);await flush();return {el,document,starters,storage,events};
}
test('each starter follows typing invalidation, survives refresh and never submits a question',async()=>{
 for(let index=0;index<3;index++){
  const server=new Server(),b=await browser(server);assert.match(b.el('pdfAnswer').textContent,/Heading remains/);
  b.starters[index].click();assert.equal(b.el('pdfQuestion').value,b.starters[index].dataset.pdfStarter);
  assert.equal(b.el('pdfAnswer').textContent,'');assert.equal(b.document.activeElement,b.el('pdfQuestion'));
  assert.equal(JSON.parse(b.storage.get('horingsklar-pdf-v1')).hiddenJob,'saved-one');
  const refreshed=await browser(server,b.storage);assert.equal(refreshed.el('pdfAnswer').textContent,'');
  assert.equal(server.routes.filter(([m,u])=>m==='POST'&&u==='/api/pdf/ask').length,0);
  assert.equal(server.routes.filter(([,u])=>u==='/api/analyse'||u==='/api/pdf/upload'||u==='/api/pdf/confirm').length,0);
 }
});
test('busy and pending guards disable starters and leave the earlier question untouched',async()=>{
 const server=new Server();server.state.job={id:'running',kind:'pdf_answer',status:'running',message:'Working',elapsed:1};
 const b=await browser(server);for(const starter of b.starters){assert.equal(starter.disabled,true);starter.click();assert.equal(b.el('pdfQuestion').value,'');}
 const storage=new Map([['horingsklar-session-v1',JSON.stringify({id:'session'})],['horingsklar-pdf-v1',JSON.stringify({session:'session',pending:'unknown',instance:'one'})]]);
 server.state.job=null;const pending=await browser(server,storage);pending.starters[0].click();assert.equal(pending.el('pdfQuestion').value,'');
 assert.equal(server.routes.some(([m])=>m==='POST'),false);
});
test('PDF jump and insufficient-support text link open/focus current sections without changing the result',async()=>{
 const r={...clone(result),points:[],citations:[],insufficient_support:true,message:'Original saved insufficient-support message.'};
 const server=new Server(r),before=JSON.stringify(server.state.job.result),b=await browser(server);
 b.el('pdfJump').click();assert.equal(b.document.activeElement,b.el('pdfHeading'));
 assert.match(b.el('pdfAnswer').textContent,/Original saved insufficient-support message/);
 assert.match(b.el('pdfAnswer').textContent,/Svaret kan likevel finnes andre steder/);
 assert.match(b.el('pdfAnswer').textContent,/betyr ikke at svaret er riktig eller fullstendig/);
 const help=b.el('pdfAnswer').children.find(e=>e.className==='review-check');help.children.find(e=>e.tagName==='button').click();
 assert.equal(b.el('pdfExtractedText').open,true);assert.equal(b.document.activeElement,b.el('pdfExtractedHeading'));
 const page=b.el('pdfPages').children[1];page.open=true;page.dispatchEvent({type:'toggle'});await flush();
 assert.match(page.textContent,/Current document page text/);
 assert.equal(JSON.stringify(server.state.job.result),before);
 assert.equal(server.routes.filter(([m])=>m==='POST').length,0);
 assert.equal(server.routes.filter(([,u])=>u.includes('/pages/')).length,1);
});
test('physical pages and optional metadata labels are truthful; answer and quote wording stay exact',async()=>{
 const server=new Server(),before=JSON.stringify(server.state.job.result),b=await browser(server);
 const pages=b.el('pdfPages').textContent;
 assert.match(pages,/Side 2 i PDF-filen · PDF-ens sidemerke: i/);
 assert.doesNotMatch(pages,/trykt|sidemerke: null|sidemerke: undefined|sidemerke: 3/);
 assert.match(b.el('pdfAnswer').textContent,/Heading remains. A room, not the whole building/);
 assert.match(b.el('pdfAnswer').textContent,/Original exact quotation. Not the whole building/);
 assert.match(b.el('pdfAnswer').textContent,/PDF-ens sidemerke: i/);
 assert.equal(JSON.stringify(server.state.job.result),before);
});

test('rejected intake diagnostics show safe fixed locations and recover without stale answer, review or POST',async()=>{
 const server=new Server();server.state.document=null;
 server.state.job={id:'rejected',kind:'pdf_extract',status:'failed',message:'Automatisk kontroll fant et mønster.',failure_code:'privacy_pattern_flagged',
  privacy_diagnostics:{version:1,items:[
   {category:'email_pattern',location:'pdf_page',page:12,count:2,snippet:'<img src=x onerror=bad>'},
   {category:'telephone_or_identifier',location:'document_metadata',field:'secret@example.test',count:1},
   {category:'contact_credit_keyword',location:'filename',count:1,filename:'91234567.pdf'},
   {category:'<script>',location:'pdf_page',page:3,count:1},
   {category:'email_pattern',location:'pdf_page',page:'<img>',count:1}],truncated:true}};
 const b=await browser(server),text=b.el('pdfError').textContent;
 assert.match(text,/PDF-side 12: E-postmønster \(2 treff\)/);
 assert.match(text,/Dokumentmetadata · Annet metadatafelt/);assert.match(text,/Filnavn/);
 assert.match(text,/Visningen er avgrenset/);assert.match(text,/Kontroller originalfilen lokalt/);
 assert.doesNotMatch(text,/secret|91234567|<img|<script|snippet/);
 assert.equal(b.el('pdfError').children.length,0);assert.equal(b.el('pdfAnswer').textContent,'');
 assert.equal(b.el('pdfPreparation').classList.contains('hidden'),true);assert.equal(b.el('pdfReviewed').checked,false);
 b.el('pdfReconnect').click();await flush();assert.equal(b.el('pdfAnswer').textContent,'');
 await browser(server,b.storage);assert.equal(server.routes.some(([m])=>m==='POST'),false);
});

test('synchronous question error carries safe diagnostics and does not resubmit on recovery',async()=>{
 const server=new Server(),original=server.fetch.bind(server);let asks=0;
 server.fetch=async(url,options={})=>{
  if(url==='/api/pdf/ask'){
   asks++;server.state.job={id:'rejected-question',kind:'pdf_answer',status:'failed',message:'Avvist spørsmål.',result:null};
   return {ok:false,status:400,json:async()=>({code:'privacy_pattern_flagged',error:'Kontroller inndata.',
    privacy_diagnostics:{version:1,items:[{category:'contact_credit_keyword',location:'question',count:1}],truncated:false}})};
  }return original(url,options);
 };
 const b=await browser(server);b.el('pdfQuestion').value='Original synthetic question';b.el('pdfAsk').click();await flush();
 assert.match(b.el('pdfError').textContent,/Spørsmålet: Kontakt- eller krediteringsord/);
 assert.equal(b.el('pdfAnswer').textContent,'');assert.equal(b.el('pdfAsk').disabled,false);
 b.el('pdfReconnect').click();await flush();assert.equal(asks,1);assert.equal(b.el('pdfAnswer').textContent,'');
});
