// Synthetic plans only. The source sampler and encoders are unchanged step 63/65.
'use strict';
const fs=require('fs'),P=require('./fingerprint_catalogue_20261029.cjs');
const B=require('./repetition_structure_20261029.cjs');
const R=require('./related_text_models_20261025.cjs'),F=require('./family_discrimination_20261027.cjs');
const OPEN=require('./idea_marathon_5_20261028.cjs').OPEN;
const INDEX=[0,1,2,3,4,7],SEED=202610290118;
const LADDER={R1:[.5,.6,.75],R2p:[8,9,10,12,14],R3:[4,6,8]};
function phrase(b,r,L){const start=r.below(b.text.length-L);return {source:start,tokens:Array.from(b.text.slice(start,start+L),x=>b.alphabet.indexOf(x))};}
function plant(trial,structure,dose){
 if(structure==='R1')return B.plant(trial,'R1',dose);
 const p=P.source(trial,0),b=B.load()[trial%9],r=R.A.rng(SEED+500000000+trial*137+(structure==='R2p'?10000000:20000000));
 let plan=null,attempts=0;
 for(attempts=1;attempts<=4096;attempts++){
  const used=Array(9).fill(0),candidate=[],seen=new Set();let feasible=true;
  if(structure==='R3'){
   const q=phrase(b,r,24+r.below(17)),members=R.ids(9).filter(()=>r.below(1000000)<300000);
   seen.add(q.tokens.join(','));candidate.push({...q,phrase:0,members});
   for(let i of members)used[i]+=q.tokens.length;
  }
  for(let j=0;j<dose;j++){
   const q=phrase(b,r,24+r.below(9)),key=q.tokens.join(',');
   if(seen.has(key)){feasible=false;break;}seen.add(key);
   const members=R.sample(R.ids(9),2,r);
   for(let i of members){used[i]+=q.tokens.length;if(used[i]>R.LENGTHS[i]-OPEN[i]-1)feasible=false;}
   candidate.push({...q,phrase:j+(structure==='R3'?1:0),members});
   if(!feasible)break;
  }
  if(feasible){plan=candidate;break;}
 }
 if(!plan)return {status:'UNPACKABLE',trial,structure,dose,attempts:4096,book:p.book};
 const pt=p.pt.map(s=>s.slice()),events=[];
 for(let i=0;i<9;i++){
  const jobs=R.shuffle(plan.filter(e=>e.members.includes(i)),r),total=jobs.reduce((s,e)=>s+e.tokens.length,0);
  const slack=pt[i].length-OPEN[i]-1-total;R.assert(slack>=0,'capacity');
  const bars=R.sample(R.ids(slack+jobs.length),jobs.length,r).sort((a,b)=>a-b);
  let last=-1,t=OPEN[i]+1;
  jobs.forEach((e,j)=>{t+=bars[j]-last-1;events.push({...e,body:i,at:t});t+=e.tokens.length;last=bars[j];});
 }
 for(let e of events)pt[e.body].splice(e.at,e.tokens.length,...e.tokens);
 let copies=0;for(let e of events){R.eq(pt[e.body].slice(e.at,e.at+e.tokens.length),e.tokens);copies++;}
 R.eq(pt.map(s=>s.length),R.LENGTHS);R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 for(let i=0;i<9;i++)R.eq(pt[i].slice(0,OPEN[i]+1),p.pt[i].slice(0,OPEN[i]+1));
 return {status:'ok',trial,structure,dose,pt,book:p.book,events,attempts,alphabet:b.alphabet,copies};
}
function packet(q){
 const p=plant(q.trial,q.structure,q.dose);if(p.status!=='ok')return {...q,...p};
 const cell=B.cells[INDEX[q.mi]],k=P.makeKey(cell,p.alphabet.length,q.trial+3000000);
 const S=p.pt.map(s=>k.context?P.contextCodec(k,s):F.encode(k,s));
 S.forEach((s,i)=>R.eq(k.context?P.contextCodec(k,s,true):F.decode(k,s),p.pt[i]));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,j)=>!j||x!==s[j-1])),'no doubles');
 return {...q,status:'ok',mechanism:cell.name,book:p.book,S,attempts:p.attempts,copy_count:p.events.length,
  phrase_count:new Set(p.events.map(e=>e.phrase)).size,copied_characters:p.events.reduce((s,e)=>s+e.tokens.length,0)};
}
function packing(dest){
 const rows=[];
 for(let [structure,doses]of Object.entries(LADDER))for(let dose of doses){
  const a=[];for(let t=0;t<200;t++){
   const q=plant(6600000+t,structure,dose);a.push({trial:q.trial,status:q.status,attempts:q.attempts,copies:q.events?.length||0});
  }
  rows.push({structure,dose,n:200,fit:a.filter(x=>x.status==='ok').length,fit_rate:a.filter(x=>x.status==='ok').length/200,
   eligible:a.filter(x=>x.status==='ok').length>=180,total_attempts:a.reduce((s,x)=>s+x.attempts,0),max_attempts:Math.max(...a.map(x=>x.attempts)),rows:a});
  process.stderr.write(JSON.stringify({...rows.at(-1),rows:undefined})+'\n');
 }
 fs.writeFileSync(dest,JSON.stringify({trial_range:[6600000,6600199],max_attempts:4096,eligibility:'at least180/200',no_encryption:true,ladder:rows},null,2)+'\n',{flag:'wx'});
}
function batch(spec,dest){
 const jobs=JSON.parse(fs.readFileSync(spec)),fd=fs.openSync(dest,'wx');
 for(let j=0;j<jobs.length;j++){fs.writeSync(fd,JSON.stringify(packet(jobs[j]))+'\n');if(j%128===0)process.stderr.write(JSON.stringify({generated:j,total:jobs.length})+'\n');}
 fs.closeSync(fd);
}
module.exports={plant,packet,LADDER};
if(require.main===module){if(process.argv[2]==='packing')packing(process.argv[3]);else batch(process.argv[2],process.argv[3]);}
