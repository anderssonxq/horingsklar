/* Offline execution of the existing PDF answer renderer in a small DOM double.
 * No browser, application service, upload or inference. Not a visual/UI review.
 */
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const [input,output]=process.argv.slice(2);
const value=JSON.parse(fs.readFileSync(input,'utf8'));
class Element {
 constructor(tag){this.tag=tag;this.children=[];this.textContent='';this.attributes={};this.classList={add(){},remove(){}};}
 append(child){this.children.push(child);}
 replaceChildren(){this.children=[];this.textContent='';}
 contains(){return false;}
 setAttribute(key,value){this.attributes[key]=value;}
}
const elements=new Map();
function el(id){if(!elements.has(id))elements.set(id,new Element('div'));return elements.get(id);}
function node(tag,text,parent){const n=new Element(tag);if(text!==null)n.textContent=text;if(parent)parent.append(n);return n;}
function link(text,url,parent){const a=node('a',text,parent);a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;}
const context={el,node,link,doc:{id:value.document_id,viewer_url:'/offline-document.pdf'},hiddenJob:null,saved:null,
 document:{activeElement:null},clearAnswer(){el('pdfAnswer').replaceChildren();}};
vm.createContext(context);
const source=fs.readFileSync(path.join(__dirname,'../web/pdf.js'),'utf8');
const begin=source.indexOf(' function renderAnswer('),end=source.indexOf('\n async function present(',begin);
if(begin<0||end<0)throw Error('Renderer boundary changed');
vm.runInContext(source.slice(begin,end),context);
context.value=value;vm.runInContext("renderAnswer(value,'offline-replay')",context);
function escape(text){return String(text).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');}
function html(n){const attrs={...n.attributes};for(const k of ['id','href','className','target','rel'])if(n[k])attrs[k==='className'?'class':k]=n[k];return '<'+n.tag+Object.entries(attrs).map(([k,v])=>' '+k+'="'+escape(v)+'"').join('')+'>'+escape(n.textContent)+n.children.map(html).join('')+'</'+n.tag+'>';}
const root=el('pdfAnswer'),paragraphs=root.children.filter(n=>n.tag==='p'&&n.children.some(c=>c.tag==='a'));
fs.writeFileSync(output,'<!doctype html><meta charset="utf-8"><title>Offline PDF answer rendering</title>'+html(root),{flag:'wx'});
console.log(JSON.stringify({answer_paragraphs:paragraphs.length,quote_sections:root.children.filter(n=>n.tag==='section').length,point_texts:paragraphs.map(n=>n.textContent)}));
