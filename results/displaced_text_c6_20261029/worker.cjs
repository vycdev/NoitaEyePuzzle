'use strict';
// Step99 wrappers. All historical source/key/codec/statistic modules are unedited.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),OUT=__dirname,seen=new Set(),read=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json')||s.endsWith('/Eye.json')||s.endsWith('/eye_packets.jsonl')||s.includes('/finite_m_redteam_20261029/')||s.includes('/marathon9_20261029/'))throw Error('forbidden input '+s);
 seen.add(s);
}return read.call(this,p,...args);};
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const W=require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');
const Base=require(ROOT+'/results/c6_cause_20261029/worker.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const C=require(ROOT+'/scripts/card_redteam_20261029.cjs');
const Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const P=JSON.parse(fs.readFileSync(OUT+'/PROTOCOL.json'));
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const overlap=(a,n,b,m)=>a<b+m&&b<a+n;
function coverage(events){const sets=R.ids(9).map(()=>new Set());for(const e of events)for(let t=0;t<e.tokens.length;t++)sets[e.body].add(e.at+t);return sets.reduce((s,x)=>s+x.size,0);}
function measure(S){return {...Base.measure(S),drop_E1W1:Q.measure(S).drop_E1W1};}
function packet(q){
 const a0=W.totalEye(q.trial,.6),base=Base.packet({...q,arm:'A2'}),key=base.keys[0];
 const pt=base.pt.map(s=>s.slice()),target=coverage(a0.events),events=[];
 let window=null,offsets=null;
 if(q.arm==='P2'){
  for(const e of a0.events){pt[e.body].splice(e.at,e.tokens.length,...e.tokens);events.push({...e});}
 }else if(q.arm==='P3'){
  const r=R.A.rng(202610299903+q.trial*181),order=R.shuffle(R.ids(9),r);
  const lengths=Array(9).fill(Math.floor(target/9));for(let j=0;j<target%9;j++)lengths[order[j]]++;
  // One interval per receiving body. Uniform start over the entire legal range.
  // The +33 bound leaves all 32 post-mismatch positions untouched.
  const ats=lengths.map((n,i)=>P.open[i]+33+r.below(pt[i].length-n-(P.open[i]+33)+1));
  for(let i=0;i<9;i++){
   const n=lengths[i],choices=[];
   for(let j=0;j<9;j++)if(j!==i)for(let s=P.open[j]+1;s+n<=pt[j].length;s++)
    if(Math.abs(ats[i]-s)>=8&&!overlap(s,n,ats[j],lengths[j]))choices.push([j,s]);
   R.assert(choices.length>0,'P3 geometry exhausted; stop without replacement');
   const [j,s]=choices[r.below(choices.length)],tokens=base.pt[j].slice(s,s+n);
   events.push({body:i,at:ats[i],source_body:j,source_at:s,tokens});
  }
  for(const e of events)pt[e.body].splice(e.at,e.tokens.length,...e.tokens);
  for(const e of events){R.eq(pt[e.source_body].slice(e.source_at,e.source_at+e.tokens.length),e.tokens);R.assert(e.at>=P.open[e.body]+33&&Math.abs(e.at-e.source_at)>=8,'P3 placement');}
  R.eq(coverage(events),target);
 }else if(q.arm==='P4'){
  const b=Books.load()[q.trial%9],r=R.A.rng(202610299904+q.trial*191),maxN=Math.max(...pt.map((s,i)=>s.length-P.open[i]-1));
  window=r.below(b.text.length-3000+1);
  // Uniform spaced subset, then uniform assignment to messages. No rejection.
  const sorted=R.sample(R.ids(3000-maxN+1-8*49),9,r).sort((a,b)=>a-b).map((x,i)=>x+49*i);
  offsets=R.shuffle(sorted,r);
  for(let i=0;i<9;i++){
   const at=P.open[i]+1,n=pt[i].length-at,tokens=Array.from(b.text.slice(window+offsets[i],window+offsets[i]+n),x=>b.alphabet.indexOf(x));
   for(let t=0;t<n;t++)if(r.below(100)<12){let a=r.below(b.alphabet.length-1);if(a>=tokens[t])a++;tokens[t]=a;}
   pt[i].splice(at,n,...tokens);
  }
  for(let i=0;i<9;i++){R.assert(offsets[i]>=0&&offsets[i]+pt[i].length-P.open[i]-1<=3000,'P4 window');for(let j=i+1;j<9;j++)R.assert(Math.abs(offsets[i]-offsets[j])>=50,'P4 spacing');}
 }else throw Error('arm');
 for(const e of events)R.eq(pt[e.body].slice(e.at,e.at+e.tokens.length),e.tokens);
 const S=pt.map(s=>C.deckCodec(key,s));
 for(let i=0;i<9;i++){R.eq(C.deckCodec(key,S[i],true),pt[i]);R.assert(S[i].every((x,t)=>!t||x!==S[i][t-1]),'adjacent double');}
 R.eq(tree(pt),R.PREFIX);R.eq(tree(S),R.PREFIX);R.eq(S.map(s=>s.length),R.LENGTHS);
 return {...q,S,values:measure(S),pt,key,key_hash:sha(key),source_hash:sha(pt),book:a0.book,language:base.language,
  independent_offsets:base.independent_offsets,base_source_hash:sha(base.pt),events,baseline_events:a0.events,
  baseline_copied_characters:target,copied_characters:coverage(events),copy_fraction:coverage(events)/1027,baseline_copy_fraction:target/1027,
  window_start:window,window_offsets:offsets,structural_rejections:0,roundtrip_characters:1027,doubles:0,opening_tree_exact:true};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  R.assert(Date.now()/1000<+deadline,'deadline');let z;
  if(mode==='batch')z=packet(jobs[i]);
  else if(mode==='measure'){
   const q=jobs[i],values=measure(q.S);
   for(const k of ['C6','b','S2','drop_E1W1'])if(q.expected&&q.expected[k]!==undefined)R.eq(values[k],q.expected[k]);
   z={id:q.id,trial:q.trial,arm:q.arm,m:q.m,values,exact:true};
  }else throw Error('mode');
  fs.writeSync(fd,JSON.stringify(z)+'\n');
  if((i+1)%64===0)process.stderr.write(JSON.stringify({mode,done:i+1,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);
 const files=[...seen].sort().map(p=>{const b=read.call(fs,p);return {path:p,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};});
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files,packets:jobs.length,synthetic_only:true},null,2)+'\n',{flag:'wx'});
}
module.exports={packet,measure};if(require.main===module)main();
