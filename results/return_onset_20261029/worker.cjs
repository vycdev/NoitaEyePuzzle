'use strict';
// Step106 changes only the source. Historical source/key/codec/C6 are unedited.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),OUT=__dirname,original=fs.readFileSync,seen=new Map();
fs.readFileSync=function(p,...args){
 if(typeof p==='string'){
  const s=path.resolve(p);
  if(s.includes('/scratch/')||s.includes('/static_label_bias_20261029/')||s.includes('/differential_rejoin_20261029/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json'))throw Error('forbidden input '+s);
  const b=original.call(this,p);seen.set(s,{path:s,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')});
 }return original.call(this,p,...args);
};
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const Base=require(ROOT+'/results/c6_cause_20261029/worker.cjs');
const W=require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');
const C=require(ROOT+'/scripts/card_redteam_20261029.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const M=require(ROOT+'/scripts/matched_dose_redteam_20261029.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
const noDouble=S=>S.every(s=>s.every((x,t)=>!t||x!==s[t-1]));

// Same order as step103: increasing fork, then increasing minimum parent member.
function forks(){
 const pair=R.ids(9).map(()=>Array(9).fill(0));let z=0,out=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[z++];
 for(let t=0;t<=24;t++){
  const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){
   const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>done.add(j));
   const children=[],used=new Set();for(const j of parent)if(!used.has(j)){
    const g=parent.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>used.add(h));children.push(g);
   }if(children.length>1)out.push({fork:t,parent,children});
  }
 }return out;
}

function blockEdit(q){
 const base=Base.packet({...q,arm:'A0'}),source=W.totalEye(q.trial,.6),book=Books.load()[q.trial%9],key=base.keys[0];
 const r=R.A.rng(106000000+q.trial*197),F=forks();let rejects={opening_tree:0,doubles:0};
 for(let attempt=1;attempt<=1000000;attempt++){
  const pt=source.pt.map(s=>s.slice()),edits=[];
  // Every replacement is in the group's shared text; later child edits inherit it.
  for(const f of F){
   const members=f.children[r.below(f.children.length)],start=r.below(book.text.length-q.L+1),at=f.fork+1;
   const tokens=Array.from(book.text.slice(start,start+q.L),x=>book.alphabet.indexOf(x));
   for(const i of members)pt[i].splice(at,q.L,...tokens);
   edits.push({...f,members,start,at,tokens});
  }
  if(!same(tree(pt),R.PREFIX)){rejects.opening_tree++;continue;}
  const S=pt.map(s=>C.deckCodec(key,s));
  if(!same(tree(S),R.PREFIX)){rejects.opening_tree++;continue;}
  if(!noDouble(S)){rejects.doubles++;continue;}
  S.forEach((s,i)=>R.eq(C.deckCodec(key,s,true),pt[i]));
  R.eq(pt.map(s=>s.length),R.LENGTHS);
  // Independent scalar physical forward and inverse replay of the supplied key.
  for(let i=0;i<9;i++){
   let deck=key.deck.slice(),emitted=[],decoded=[];
   for(let t=0;t<pt[i].length;t++){
    const a=pt[i][t];emitted.push(deck[key.read[a]]);
    const b=key.read.findIndex(p=>deck[p]===S[i][t]);decoded.push(b);
    deck=key.actions[a].map(p=>deck[p]);
   }R.eq(emitted,S[i]);R.eq(decoded,pt[i]);
  }
  const H=M.detectorFields(S).H;
  return {...q,S,H,pt,key,edits,structural_attempts:attempt,rejections:rejects,values:Base.measure(S),
    baseline_events:source.events,baseline_source_hash:sha(source.pt),source_hash:sha(pt),key_hash:sha(key),book:source.book,
    language:base.language,roundtrip_characters:1027,physical_replay:true,doubles:0,opening_tree_exact:true};
 }throw Error('structural cap; no replacement');
}
function io(dst,n){fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen.values()],packets:n},null,2)+'\n');}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='preflight'){Books.load();fs.writeFileSync(dst,JSON.stringify({forks:forks()}));io(dst,0);return;}
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  R.assert(Date.now()/1000<+deadline,'deadline');
  const z=blockEdit(jobs[i]);fs.writeSync(fd,JSON.stringify(z)+'\n');
  if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }fs.closeSync(fd);io(dst,jobs.length);
}
module.exports={blockEdit,forks};if(require.main===module)main();
