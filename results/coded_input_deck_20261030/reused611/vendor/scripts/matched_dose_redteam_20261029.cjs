'use strict';
// Synthetic source/encoder and frozen-detector adapter. No historical scorer imports.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const R=require('./related_text_models_20261025.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
const B=require('./repetition_structure_20261029.cjs');
const E=require('./repeat_map_redteam_synthetic_20261029.cjs');
const P=require('./fingerprint_catalogue_20261029.cjs');
const F=require('./family_discrimination_20261027.cjs');
const OPEN=require('./idea_marathon_5_20261028.cjs').OPEN;
const OUT=path.resolve(__dirname,'../results/matched_dose_redteam_20261029'),GEN=OUT+'/generated';
const ae=h=>D.EXPECTED.some(([,i,s,j,t,L])=>h.i===i&&h.j===j&&h.start===s&&h.other_start===t&&h.length===L);
function flatness(S){
 const counts=Array(83).fill(0);let n=0;for(const s of S)for(const x of s){R.assert(x>=0&&x<83,'83bin range');counts[x]++;n++;}
 // Algebraic integer numerator; same Pearson statistic, avoids accumulating rounding.
 return (83*counts.reduce((a,b)=>a+b*b,0)-n*n)/n;
}
function normalizedBook(trial,noSpaces){
 const b=B.load()[trial%9];return noSpaces?{...b,text:b.text.replaceAll(' ',''),alphabet:b.alphabet.replaceAll(' ','')}:b;
}
function noSpaceBackground(trial){
 const b=normalizedBook(trial,true),r=R.A.rng(202610292314+300000000+trial*107),A=b.alphabet.length;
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
 return {pt,book:{id:b.book,language:b.language,start},alphabet:b.alphabet};
}
function generalizedEye(trial,multiplier,noSpaces=false){
 const p=noSpaces?noSpaceBackground(trial):P.source(trial,0),b=normalizedBook(trial,noSpaces);
 const r=R.A.rng(202610290103+500000000+trial*137),rr=R.A.rng(202610290201+700000000+trial*151);
 const originalL=24+r.below(17),source=r.below(b.text.length-originalL),L=Math.min(originalL,30);
 const tokens=Array.from(b.text.slice(source,source+L),x=>b.alphabet.indexOf(x));
 let events=[];
 for(let i=0;i<9;i++)if(r.below(1000000)<Math.round(.6*multiplier*1000000)){
  // Positions use original length, exactly as inherited R1 before the cap30 adapter.
  const at=OPEN[i]+1+r.below(p.pt[i].length-OPEN[i]-originalL);
  if(![1,2].includes(i))events.push({phrase:0,body:i,at,source,tokens});
 }
 const pt=p.pt.map(s=>s.slice());
 [1,2].forEach((body,k)=>{const lo=OPEN[body]+1,hi=pt[body].length-L-[30,35][k];if(hi<lo)return;const at=lo+rr.below(hi-lo+1);
  for(const t of [at,at+[30,35][k]])events.push({phrase:0,body,at:t,source,tokens});
 });
 for(const e of events)pt[e.body].splice(e.at,L,...tokens);
 for(const e of events)R.eq(pt[e.body].slice(e.at,e.at+L),tokens);
 R.eq(pt.map(s=>s.length),R.LENGTHS);R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 for(let i=0;i<9;i++)R.eq(pt[i].slice(0,OPEN[i]+1),p.pt[i].slice(0,OPEN[i]+1));
 R.assert(events.filter(e=>e.body===1||e.body===2).length===4,'four forced copies');
 return {status:'ok',trial,pt,book:p.book,alphabet:b.alphabet,events,motif_length:L,original_motif_length:originalL};
}
function plan(q){
 if(q.law==='original')return B.plant(q.trial,'R1',.6);
 if(q.dose===1&&!q.no_spaces)return E.eyeVariant(q.trial);
 // Forced core always has a motif, even when optional R1 memberships are all absent.
 return generalizedEye(q.trial,q.dose,q.no_spaces);
}
function detectorFields(S){
 const H=D.detect(S).canonical.sort((a,b)=>a.i-b.i||a.j-b.j||a.start-b.start||a.other_start-b.other_start);
 const offsets=new Map();let extras=0;
 for(const h of H){h.ae=ae(h);extras+=!h.ae;const key=h.i+','+h.j;if(!offsets.has(key))offsets.set(key,new Set());offsets.get(key).add(h.offset);}
 return {H,passages:H.length,extras,max_offsets:Math.max(0,...[...offsets.values()].map(s=>s.size))};
}
function packet(q,measure=true){
 const p=plan(q);R.assert(p.status==='ok','unpackable source; no replacement');
 if(q.law==='eye'&&q.dose===1&&!q.no_spaces){const z=generalizedEye(q.trial,1,false);R.eq(p.pt,z.pt);R.eq(p.events.map(e=>[e.body,e.at,e.tokens]),z.events.map(e=>[e.body,e.at,e.tokens]));}
 const key=P.makeKey(B.cells[q.mi],p.alphabet.length,q.trial+3000000),S=p.pt.map(s=>F.encode(key,s));
 S.forEach((s,i)=>R.eq(F.decode(key,s),p.pt[i]));R.eq(S.map(s=>s.length),R.LENGTHS);
 R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'adjacent double');
 const space=p.alphabet.indexOf(' ');
 return {...q,status:'ok',name:B.cells[q.mi].name,book:p.book,S,flatness:flatness(S),plaintext_flatness:flatness(p.pt),copy_count:p.events.length,
  copied_characters:p.events.reduce((n,e)=>n+e.tokens.length,0),motif_length:p.events[0]?.tokens.length,space_count:p.pt.flat().filter(x=>x===space).length,
  roundtrip_characters:S.reduce((n,s)=>n+s.length,0),...(measure?detectorFields(S):{})};
}
function packing(){
 const protocol=JSON.parse(fs.readFileSync(OUT+'/PROTOCOL.json')),rows=[];
 for(const [arm,dose,no_spaces]of [['half',.5,false],['onehalf',1.5,false],['no_spaces',1,true]]){
  const r=[];for(const trial of protocol.seeds.packing){try{const p=generalizedEye(trial,dose,no_spaces);r.push({trial,status:p.status,copies:p.events.length,motif_length:p.motif_length});}catch(e){r.push({trial,status:'UNPACKABLE',cause:e.message});}}
  rows.push({arm,dose,no_spaces,n:r.length,fit:r.filter(x=>x.status==='ok').length,rows:r});
 }
 fs.writeFileSync(OUT+'/PACKING.json',JSON.stringify({no_encryption:true,rows},null,2)+'\n',{flag:'wx'});
}
function run(){
 const mode=process.argv[2];if(mode==='packing'){packing();return;}
 const jobs=JSON.parse(fs.readFileSync(process.argv[3])),fd=fs.openSync(GEN+'/'+mode+'_packets.jsonl','wx');
 for(let j=0;j<jobs.length;j++){
  const q=jobs[j],p=mode==='crosscheck'?{...q,...detectorFields(q.S)}:packet(q,mode!=='sensitivity');
  fs.writeSync(fd,JSON.stringify(p)+'\n');if(j%100===0)process.stderr.write(JSON.stringify({mode,done:j,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);
}
module.exports={flatness,detectorFields,generalizedEye,packet};if(require.main===module)run();
