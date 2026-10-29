'use strict';
// Owned adapter. Historical factories are imported unchanged, never written.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const H='/Users/vycdev/code/NoitaEyePuzzle', F=H+'/results/marathon18_late_resync_20261029';
const seen=new Set(),read=fs.readFileSync,own=__dirname+path.sep;
const allowed=new Set(JSON.parse(read(path.join(__dirname,'ACCESS.json'))).files);
fs.readFileSync=function(p,...a){if(typeof p==='string'){const s=path.resolve(p);if(!s.startsWith(own)&&!allowed.has(s))throw Error('undeclared read '+s);seen.add(s);}return read.call(this,p,...a);};
const TC=require(F+'/tc109.cjs'),E=require(F+'/encoders.cjs');
const Q=require(H+'/scripts/s2_robust_null_20261029.cjs'),R=require(H+'/scripts/related_text_models_20261025.cjs'),B=require(H+'/scripts/repetition_structure_20261029.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20],ARMS=['TB3','FA16','SR12'];
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([306000000,...tags])).digest().readUInt32LE(0));}
function tree(pt){return pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t)));}
function forks(){const pair=R.ids(9).map(()=>Array(9).fill(0));let z=0,out=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[z++];
 for(let t=0;t<=24;t++){const seen=new Set();for(let i=0;i<9;i++)if(!seen.has(i)){
  const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>seen.add(j));const children=[],done=new Set();
  for(const j of parent)if(!done.has(j)){const g=parent.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>done.add(h));children.push(g);}
  if(children.length>1)out.push({fork:t,members:parent,children});
 }}return out;}
function source(trial,L,quota){const p=Q.source(trial,'A'),book=B.load()[trial%9],pt=p.pt.map(s=>s.slice()),ops=[];
 for(const [index,f] of forks().entries()){const r=rand('fork',trial,index),start=r.below(book.text.length-48+1),tokens=Array.from(book.text.slice(start,start+L),x=>book.alphabet.indexOf(x));ops.push({...f,kind:'fork',index,at:f.fork+1,start,tokens});}
 for(let index=0;index<quota;index++){const r=rand('extra',trial,index),start=r.below(book.text.length-24+1),tokens=Array.from(book.text.slice(start,start+24),x=>book.alphabet.indexOf(x));const n=r.below(4)===0?3:2,members=R.shuffle(R.ids(9),r).slice(0,n),lo=Math.max(...members.map(i=>OPEN[i]))+1,hi=Math.min(...members.map(i=>pt[i].length))-24;R.assert(hi>=lo,'source geometry');ops.push({kind:'extra',index,members,at:lo+r.below(hi-lo+1),start,tokens});}
 const owners=pt.map(s=>s.map(()=>-1));
 for(const [o,e] of ops.entries()){e.intended=e.members.length*e.tokens.length;e.applied=0;e.protected=0;e.clipped=0;e.changed=0;
  for(const i of e.members)for(let k=0;k<e.tokens.length;k++){const t=e.at+k;if(t>=pt[i].length){e.clipped++;continue;}if(t<=OPEN[i]){e.protected++;continue;}e.applied++;e.changed+=pt[i][t]!==e.tokens[k];pt[i][t]=e.tokens[k];owners[i][t]=o;}}
 for(const [o,e] of ops.entries()){e.surviving_assignments=0;e.final_matching=0;e.realized_all_equal=0;e.realized_prefix=0;let prefix=true;
  for(const i of e.members)for(let k=0;k<e.tokens.length;k++){const t=e.at+k;if(t<=OPEN[i]||t>=pt[i].length)continue;e.surviving_assignments+=owners[i][t]===o;e.final_matching+=pt[i][t]===e.tokens[k];}
  e.overwritten=e.applied-e.surviving_assignments;
  for(let k=0;k<e.tokens.length;k++){const t=e.at+k,ok=e.members.every(i=>t<pt[i].length&&pt[i][t]===pt[e.members[0]][t]);e.realized_all_equal+=ok;if(prefix&&ok)e.realized_prefix++;else prefix=false;}}
 const baseline_events=(p.events||[]).map(e=>({...e,final_matching:e.tokens.reduce((n,a,k)=>n+(pt[e.body][e.at+k]===a),0),untouched_assignments:e.tokens.reduce((n,a,k)=>n+(owners[e.body][e.at+k]===-1),0)}));
 R.eq(pt.map(s=>s.length),R.LENGTHS);R.eq(tree(pt),R.PREFIX);pt.forEach((s,i)=>R.eq(s.slice(0,OPEN[i]+1),p.pt[i].slice(0,OPEN[i]+1)));
 const key=TC.makeKey({m:16,level:3,c:.015673386,trial},p.alphabet.length);
 return {trial,cell:`L${L}Q${quota}`,L,quota,language:trial%9<3?'en':'fi',book:p.book,alphabet:p.alphabet,pt,base_pt:p.pt,ops,baseline_events,base_key:key,source_hash:sha(pt),base_source_hash:sha(p.pt),base_key_hash:sha(key),rejections:0};
}
function encode(p){return ARMS.map(id=>{const key=E.key(id,p.base_key,p.trial),engine=E.engine(key),S=[],trace=[];
 for(const pt of p.pt){const z=engine.codec(pt);R.eq(engine.codec(z.out,true).out,pt);S.push(z.out);trace.push({guards:z.guards});}
 R.eq(tree(S),R.PREFIX);return {id,trial:p.trial,cell:p.cell,language:p.language,book:p.book,pt:p.pt,S,key,trace,source_hash:p.source_hash,base_key_hash:p.base_key_hash};});}
const [mode,input,output]=process.argv.slice(2);const jobs=JSON.parse(fs.readFileSync(input)),fd=fs.openSync(output,'wx');
for(const j of jobs){if(Date.now()>Date.parse('2026-10-29T23:37:50Z'))throw Error('research deadline');
 if(mode==='source')for(const L of [8,24,48])for(const quota of [0,1,2])fs.writeSync(fd,JSON.stringify(source(j,L,quota))+'\n');
 else if(mode==='encode')for(const q of encode(j))fs.writeSync(fd,JSON.stringify(q)+'\n');else throw Error('mode');}
fs.closeSync(fd);fs.writeFileSync(output+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
