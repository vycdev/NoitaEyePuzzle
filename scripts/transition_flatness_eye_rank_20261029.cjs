'use strict';
// Synthetic-only source arms; target arrays are blocked by the inherited worker.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const W=require('./mixing_dial_confirmation_20261029.cjs');
const R=require('./related_text_models_20261025.cjs'),B=require('./repetition_structure_20261029.cjs');
const P=require('./fingerprint_catalogue_20261029.cjs'),F=require('./family_discrimination_20261027.cjs');
const OPEN=require('./idea_marathon_5_20261028.cjs').OPEN;
const originalSource=P.source,books=B.load(),fullTexts=books.map(b=>b.text);
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function halfSource(trial,dose){
 R.eq(dose,0);const b=books[trial%9],r=R.A.rng(202610292314+300000000+trial*107),A=b.alphabet.length;
 const start=r.below(b.text.length-400),base=Array.from(b.text.slice(start,start+400),x=>b.alphabet.indexOf(x));
 const pt=R.LENGTHS.map(n=>base.slice(0,n)),pair=R.ids(9).map(()=>Array(9).fill(0));let k=0;
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
 for(let t=0;t<=24;t++){
  const seen=new Set();for(let i=0;i<9;i++)if(!seen.has(i)){
   const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>seen.add(j));
   const groups=[],done=new Set();for(let a of parent)if(!done.has(a)){
    const g=parent.filter(j=>j===a||pair[a][j]>t);g.forEach(j=>done.add(j));groups.push(g);
   }
   if(groups.length>1){const letters=R.sample(R.ids(A),groups.length,r);groups.forEach((g,q)=>g.forEach(j=>pt[j][t]=letters[q]));}
   else if(parent.length>1){const v=pt[parent[0]][t];parent.forEach(j=>pt[j][t]=v);}
  }
 }
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<pt[i].length;t++)if(r.below(100)<12){let a=r.below(A-1);if(a>=pt[i][t])a++;pt[i][t]=a;}
 R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {pt,c:{alphabet:b.alphabet},book:{id:b.book,language:b.language,start,absolute_start:start+(b.half_offset||0)},inserts:[]};
}
function setHalf(on){
 books.forEach((b,i)=>{b.half_offset=on?Math.floor(fullTexts[i].length/2):0;b.text=fullTexts[i].slice(b.half_offset);});
 P.source=on?halfSource:originalSource;
}
function packet(q){
 setHalf(q.arm==='second_half');
 let p;if(q.arm==='no_copies'){
  const z=P.source(q.trial,0);p={...z,alphabet:books[q.trial%9].alphabet,events:[]};
 }else p=W.totalEye(q.trial);
 let z;
 if(q.unconstrained){
  const r=R.A.rng(202610290615+q.trial*173),key={family:'full_xgak',deck:R.shuffle(R.ids(83),r),actions:R.ids(p.alphabet.length).map(()=>R.shuffle(R.ids(83),r))};
  const S=p.pt.map(s=>F.encode(key,s));S.forEach((s,i)=>R.eq(F.decode(key,s),p.pt[i]));
  // Independent physical update-before-output replay.
  p.pt.forEach((s,i)=>{let d=key.deck.slice();const a=[];for(const x of s){d=key.actions[x].map(j=>d[j]);a.push(d[0]);}R.eq(a,S[i]);});
  z={S,key_hash:sha(JSON.stringify(key)),roundtrip_characters:1027};
 }else z=W.cipher(p,q.m,q.trial);
 return {...q,book:p.book,...z,copies:p.events.length,half_offset:books[q.trial%9].half_offset||0};
}
function run(){
 const jobs=JSON.parse(fs.readFileSync(process.argv[2])),dest=process.argv[3],deadline=+process.argv[4],fd=fs.openSync(dest,'wx');
 // Verify the half-window adapter without truncation against the inherited source.
 books.forEach((b,i)=>b.half_offset=0);for(let t=30090000;t<30090032;t++)R.eq(halfSource(t,0).pt,originalSource(t,0).pt);
 for(let i=0;i<jobs.length;i++){
  if(Date.now()/1000>=deadline)throw Error('deadline');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');
  if(i%128===0)process.stderr.write(JSON.stringify({done:i,total:jobs.length})+'\n');
 }fs.closeSync(fd);console.log(JSON.stringify({packets:jobs.length,source_adapter_controls:32}));
}
if(require.main===module)run();module.exports={halfSource,packet};
