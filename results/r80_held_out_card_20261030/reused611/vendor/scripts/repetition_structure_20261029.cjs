// Synthetic-only phrase planting. No Eye inputs or published fingerprint reads.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const P=require('./fingerprint_catalogue_20261029.cjs'),R=require('./related_text_models_20261025.cjs');
const F=require('./family_discrimination_20261027.cjs'),M=require('./idea_marathon_5_20261028.cjs');
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'results/repetition_structure_catalogue_20261029');
const SEED=202610290103,OPEN=M.OPEN,sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const old=JSON.parse(fs.readFileSync(path.join(ROOT,'results/fingerprint_catalogue_20261029/PROTOCOL.json')));
const names=['pure_rotation','cycle83_anchor_site','cycle83_swap1_100','cycle83_cycle3_50','nonabelian_letter_permutations','U1_register1','U2_3x5','U4_packet36'];
const cells=names.map(name=>old.cells.find(c=>c.name===name&&c.dose===0));
let books;
function load(){if(books)return books;books=old.source.books.map(b=>{
 const raw=fs.readFileSync(path.join(process.env.NOITA_DATA_ROOT||'/Users/vycdev/code/NoitaEyePuzzle',b.path));
 R.assert(sha(raw)===b.sha256,'source pin '+b.path);
 const alphabet=b.language==='en'?'ABCDEFGHIJKLMNOPQRSTUVWXYZ ':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ';
 return {...b,text:M.normalize(raw.toString('utf8'),b.language),alphabet};
});return books;}
function phrase(b,r,L){const start=r.below(b.text.length-L);return {start,tokens:Array.from(b.text.slice(start,start+L),x=>b.alphabet.indexOf(x))};}
function plant(trial,structure,dose){
 const p=P.source(trial,0),b=load()[trial%9],r=R.A.rng(SEED+500000000+trial*137+(structure==='R2'?10000000:0));
 const pt=p.pt.map(s=>s.slice()),events=[];let attempts=1;
 if(structure==='R1'){
  const q=phrase(b,r,24+r.below(17));
  for(let i=0;i<9;i++)if(r.below(1000000)<Math.round(dose*1000000)){
   const t=OPEN[i]+1+r.below(pt[i].length-OPEN[i]-q.tokens.length);
   events.push({phrase:0,body:i,at:t,source:q.start,tokens:q.tokens});
  }
 }else if(dose>0){
  // Reject infeasible whole plans before encryption/detection; report the exact cost.
  // Each proposal has independent uniform lengths24..40, pair/triple(.25), bodies.
  let plan=null;
  for(attempts=1;attempts<=4096;attempts++){
   const used=Array(9).fill(0),candidate=[],seen=new Set();let feasible=true;
   for(let j=0;j<dose;j++){
    const L=24+r.below(17),q=phrase(b,r,L),key=q.tokens.join(',');
    if(seen.has(key)){feasible=false;break;}seen.add(key);
    const members=R.sample(R.ids(9),r.below(4)===0?3:2,r);
    for(let i of members){used[i]+=L;if(used[i]>pt[i].length-OPEN[i]-1)feasible=false;}
    candidate.push({phrase:j,members,source:q.start,tokens:q.tokens});
    if(!feasible)break;
   }
   if(feasible){plan=candidate;break;}
  }
  if(!plan)return {status:'UNPACKABLE',trial,structure,dose,attempts:4096,book:p.book};
  // For each body, random order and uniformly chosen stars-and-bars slack gaps.
  for(let i=0;i<9;i++){
   const jobs=R.shuffle(plan.filter(e=>e.members.includes(i)),r),total=jobs.reduce((s,e)=>s+e.tokens.length,0);
   const slack=pt[i].length-OPEN[i]-1-total;
   const bars=R.sample(R.ids(slack+jobs.length),jobs.length,r).sort((a,b)=>a-b);
   let last=-1,t=OPEN[i]+1;
   jobs.forEach((e,j)=>{t+=bars[j]-last-1;events.push({...e,body:i,at:t});t+=e.tokens.length;last=bars[j];});
  }
 }
 for(let e of events)pt[e.body].splice(e.at,e.tokens.length,...e.tokens);
 for(let e of events)R.eq(pt[e.body].slice(e.at,e.at+e.tokens.length),e.tokens);
 R.eq(pt.map(s=>s.length),R.LENGTHS);R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {status:'ok',trial,structure,dose,pt,book:p.book,events,attempts,alphabet:b.alphabet};
}
function packet(mi,trial,structure,dose){
 const p=plant(trial,structure,dose);if(p.status!=='ok')return p;
 const cell=cells[mi],k=P.makeKey(cell,p.alphabet.length,trial+3000000);
 const S=p.pt.map(s=>k.context?P.contextCodec(k,s):F.encode(k,s));
 S.forEach((s,i)=>R.eq(k.context?P.contextCodec(k,s,true):F.decode(k,s),p.pt[i]));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,j)=>!j||x!==s[j-1])),'no doubles');
 return {status:'ok',mechanism:cell.name,mi,trial,structure,dose,book:p.book,S,attempts:p.attempts,
  phrase_count:new Set(p.events.map(e=>e.phrase)).size,copy_count:p.events.length,
  triples:p.events.length?new Set(p.events.filter(e=>e.members&&e.members.length===3).map(e=>e.phrase)).size:0};
}
function batch(specFile,outFile){
 const jobs=JSON.parse(fs.readFileSync(specFile)),fd=fs.openSync(outFile,'wx');
 for(let j=0;j<jobs.length;j++){const q=jobs[j],x=packet(q.mi,q.trial,q.structure,q.dose);fs.writeSync(fd,JSON.stringify({...q,...x})+'\n');
  if(j%128===0)process.stderr.write(JSON.stringify({generated:j,total:jobs.length})+'\n');
 }fs.closeSync(fd);
}
function controls(){
 const rows=[];let characters=0,copies=0;
 for(let t=0;t<128;t++)for(let structure of ['R1','R2']){
  const dose=structure==='R1'?[0,.15,.3,.5,.75,1][t%6]:[0,2,4,7,11,16][t%6];
  const a=plant(4000000+t,structure,dose),z=plant(4000000+t,structure,dose);R.eq(a,z);
  rows.push({trial:t,structure,dose,status:a.status,attempts:a.attempts,copies:a.events?.length||0});
  if(a.status==='ok'){characters+=a.pt.flat().length;copies+=a.events.length;}
 }
 let roundtrips=0;for(let mi=0;mi<8;mi++)for(let t=0;t<4;t++){packet(mi,4100000+t,t%2?'R1':'R2',t%2?.5:4);roundtrips++;}
 fs.writeFileSync(path.join(OUT,'GENERATOR_CONTROLS.json'),JSON.stringify({determinism_checks:rows.length,length_opening_and_copy_checks:rows.filter(x=>x.status==='ok').length,copies_checked:copies,characters,encoder_roundtrips:roundtrips,rows},null,2)+'\n',{flag:'wx'});
}
module.exports={plant,packet,cells,SEED,load};
if(require.main===module){if(process.argv[2]==='controls')controls();else batch(process.argv[2],process.argv[3]);}
