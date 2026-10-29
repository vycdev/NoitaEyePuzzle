'use strict';
// Step121 changes source only; reuse the frozen step109 TC factory verbatim.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT='/Users/vycdev/code/NoitaEyePuzzle-lane2',seen=new Set(),orig=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(s))throw Error('forbidden '+s);seen.add(s);}return orig.call(this,p,...args);};
const TC=require(ROOT+'/results/two_class_deck_20261029/worker.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([+(process.env.SOURCE_NAMESPACE||121000000),...tags])).digest().readUInt32LE(0));}
function forks(){
 const pair=R.ids(9).map(()=>Array(9).fill(0));let z=0,out=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[z++];
 for(let t=0;t<=24;t++){const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){
  const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>done.add(j));const children=[],used=new Set();
  for(const j of parent)if(!used.has(j)){const g=parent.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>used.add(h));children.push(g);}
  if(children.length>1)out.push({fork:t,parent,children});
 }}return out;
}
function editedSource(q){
 const source=Q.source(q.trial,'A'),book=Books.load()[q.trial%9],r=rand('source',q.id,q.trial),F=forks();
 const protectedSites=R.ids(9).map(()=>new Set());
 for(const e of source.events||[])for(let t=e.at;t<e.at+e.tokens.length;t++)protectedSites[e.body].add(t);
 const rejects={opening_tree:0,doubles:0}, proposals=[];
 for(let attempt=1;attempt<=100000;attempt++){
  const pt=source.pt.map(s=>s.slice()),edits=[];
  for(const f of F){
   const members=f.children[r.below(f.children.length)],L=q.id==='TB3'?3:q.id==='TB6'?6:q.id==='TF'?6+r.below(7):8+r.below(25),at=f.fork+1;
   const start=r.below(book.text.length-L+1),tokens=Array.from(book.text.slice(start,start+L),x=>book.alphabet.indexOf(x));
   let changed=0,masked=0;
   if(q.id==='TF'){
    // Hierarchical latent law: later descendant forks supersede parent plans.
    // Restore this node's distinct fork letters, then install its common tail.
    for(const child of f.children)for(const i of child)pt[i][f.fork]=source.pt[i][f.fork];
    const tailStart=r.below(book.text.length-64+1),tail=Array.from(book.text.slice(tailStart,tailStart+64),x=>book.alphabet.indexOf(x));
    for(const i of f.parent)for(let k=0;k<64&&at+L+k<pt[i].length;k++)pt[i][at+L+k]=tail[k];
    edits.push({...f,members,L,at,start,tokens,tailStart,tail,latent_common_length:64});
   }
   if(q.id==='TM'){
    for(let k=0;k<L;k++){
     const t=at+k;if(!r.below(2))continue;
     if(members.some(i=>t>=pt[i].length||protectedSites[i].has(t))){masked++;continue;}
     let a=r.below(book.alphabet.length-1);if(a>=pt[members[0]][t])a++;
     for(const i of members){changed+=pt[i][t]!==a;pt[i][t]=a;}
    }
   }else for(const i of members){changed+=tokens.reduce((n,a,k)=>n+(pt[i][at+k]!==a),0);pt[i].splice(at,L,...tokens);}
   if(q.id!=='TF')edits.push({...f,members,L,at,start,tokens,changed,masked});
  }
  const valid=same(tree(pt),R.PREFIX);
  if(q.audit) proposals.push({pt:pt.map(x=>x.slice()),edits,valid});
  if(q.repair){
   const bad=[]; let z=0;
   for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){const d=R.PREFIX[z++];for(let t=0;t<=d;t++)if((pt[i][t]===pt[j][t]) !== (t<d))bad.push(t);}
   const columns=[...new Set(bad)].sort((a,b)=>a-b);
   for(const t of columns)for(let i=0;i<9;i++)pt[i][t]=source.pt[i][t];
   R.assert(same(tree(pt),R.PREFIX),'repair tree');
   return {...source,pt,edits,structural_attempts:1,rejections:rejects,baseline_source_hash:sha(source.pt),baseline_events:source.events,proposals,columns};
  }
  if(!valid){rejects.opening_tree++;continue;}
  return {...source,pt,edits,structural_attempts:attempt,rejections:rejects,baseline_source_hash:sha(source.pt),baseline_events:source.events,...(q.audit?{proposals}: {})};
 }throw Error('source structural cap');
}
function packet(q){
 if(q.id==='T0')return {...TC.packet(q),edits:[],structural_attempts:1,rejections:{opening_tree:0,doubles:0}};
 const p=editedSource(q),key=TC.makeKey(q,p.alphabet.length),S=[],trace=[];
 for(const input of p.pt){const z=TC.codec(key,input);R.eq(TC.codec(key,z.out,true).out,input);S.push(z.out);trace.push({guards:z.guards});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 const qout={...q,S,pt:p.pt,key,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},key_hash:sha(key),source_hash:sha(p.pt),book:p.book,language:q.trial%9<3?'en':'fi',roundtrip_characters:1027,doubles:0,H:D.detect(S).canonical,trace,edits:p.edits,structural_attempts:p.structural_attempts,rejections:p.rejections,baseline_events:p.baseline_events,baseline_source_hash:p.baseline_source_hash};
 if(q.audit){qout.proposals=p.proposals;qout.columns=p.columns||[];}
 if(q.id==='TF')qout.tail_audit=p.edits.map(e=>{let exact=0;for(let k=0;k<64;k++){const t=e.at+e.L+k;if(e.parent.some(i=>t>=p.pt[i].length)||!e.parent.every(i=>p.pt[i][t]===e.tail[k]))break;exact++;}return {fork:e.fork,L:e.L,latent_common:64,realized_unchanged_prefix:exact,available:Math.min(...e.parent.map(i=>p.pt[i].length))-e.at-e.L};});
 if(q.id==='TM')qout.protected_motifs_intact=(p.baseline_events||[]).every(e=>same(p.pt[e.body].slice(e.at,e.at+e.tokens.length),e.tokens));
 R.assert(q.id!=='TM'||qout.protected_motifs_intact,'motif mask');return qout;
}
function main(){const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){R.assert(Date.now()/1000<+deadline,'deadline');const q=jobs[i];fs.writeSync(fd,JSON.stringify(mode==='replay'?TC.packet(q):packet(q))+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');}
 fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort()},null,2)+'\n');}
module.exports={packet,forks};if(require.main===module)main();
