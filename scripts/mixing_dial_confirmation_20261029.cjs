'use strict';
// Synthetic-only worker. No Eye arrays, maps, historical answers, or scratch reads.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),seen=new Set(),readFile=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/eye_packets.jsonl')||s.endsWith('/MAPS.json'))throw Error('Forbidden target read '+s);
 seen.add(s);
}return readFile.call(this,p,...args);};
const R=require('./related_text_models_20261025.cjs'),B=require('./repetition_structure_20261029.cjs');
const P=require('./fingerprint_catalogue_20261029.cjs'),F=require('./family_discrimination_20261027.cjs');
const E=require('./repeat_map_redteam_synthetic_20261029.cjs'),M=require('./matched_dose_redteam_20261029.cjs');
const K=require('./mixing_dial_flatness_20261029.cjs');
const OPEN=require('./idea_marathon_5_20261028.cjs').OPEN;
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');

function totalEye(trial,membership=.6,forceZero=false){
 // Same motif, membership draws (including discarded bodies1/2), optional
 // positions, background, and forced-position streams as the old eyeVariant.
 // Retain the motif when no optional memberships occur; do not reject the draw.
 const p=P.source(trial,0),b=B.load()[trial%9];
 const r=R.A.rng(202610290103+500000000+trial*137),rr=R.A.rng(202610290201+700000000+trial*151);
 const originalL=24+r.below(17),source=r.below(b.text.length-originalL),L=Math.min(originalL,30);
 const tokens=Array.from(b.text.slice(source,source+L),x=>b.alphabet.indexOf(x));
 const events=[];let optional=0;
 for(let i=0;i<9;i++){
  const on=r.below(1000000)<Math.round(membership*1000000)&&!forceZero;
  if(on){optional++;const at=OPEN[i]+1+r.below(p.pt[i].length-OPEN[i]-originalL);
   if(![1,2].includes(i))events.push({phrase:0,body:i,at,source,tokens});
  }
 }
 const pt=p.pt.map(s=>s.slice());
 [1,2].forEach((body,k)=>{const lo=OPEN[body]+1,hi=pt[body].length-L-[30,35][k];R.assert(hi>=lo,'geometry');
  const at=lo+rr.below(hi-lo+1);for(const pos of [at,at+[30,35][k]])events.push({phrase:0,body,at:pos,source,tokens});
 });
 for(const e of events)pt[e.body].splice(e.at,L,...tokens);
 for(const e of events)R.eq(pt[e.body].slice(e.at,e.at+L),tokens);
 R.eq(pt.map(s=>s.length),R.LENGTHS);R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 for(let i=0;i<9;i++)R.eq(pt[i].slice(0,OPEN[i]+1),p.pt[i].slice(0,OPEN[i]+1));
 R.eq(events.filter(e=>[1,2].includes(e.body)).length,4);
 return {status:'ok',trial,pt,book:p.book,alphabet:b.alphabet,events,optional_count:optional,motif_length:L,original_motif_length:originalL};
}
function cipher(p,m,trial){
 const key=K.makeKey(m,p.alphabet.length,trial),S=p.pt.map(s=>F.encode(key,s));
 S.forEach((s,i)=>R.eq(F.decode(key,s),p.pt[i]));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 // Independent scalar physical replay of both emission conventions.
 for(let i=0;i<9;i++){let d=key.deck.slice();const out=[];for(const a of p.pt[i]){
  const next=key.actions[a].map(j=>d[j]);out.push(key.family==='near_class'?d[key.read[a]]:next[0]);d=next;
 }R.eq(out,S[i]);}
 return {S,key_hash:sha(JSON.stringify(key)),roundtrip_characters:1027};
}
function run(mode,jobs,dest,deadline){
 const fd=fs.openSync(dest,'wx');let count=0;
 const emit=x=>{fs.writeSync(fd,JSON.stringify(x)+'\n');count++;};
 if(mode==='audit'){
  for(const cohort of jobs){const rows=fs.readFileSync(ROOT+'/'+cohort.path,'utf8').trim().split('\n');
   for(const line of rows){if(Date.now()/1000>=deadline)throw Error('deadline');const q=JSON.parse(line),p=E.eyeVariant(q.trial);
    R.eq(p.status,'ok');const z=cipher(p,q.m,q.trial);R.eq(z.S,q.S);
    emit({cohort:cohort.name,trial:q.trial,m:q.m,book:q.book,key_hash:z.key_hash,cipher_sha:sha(JSON.stringify(q.S)),regenerated:true});
   }
  }
 }else for(const q of jobs){
  if(Date.now()/1000>=deadline)throw Error('deadline');
  const p=totalEye(q.trial,q.membership??.6,q.force_zero??false);
  if(mode==='packing'){
   const out={...q,book:p.book,status:p.status,optional_count:p.optional_count,copies:p.events.length,forced_copies:4,motif_length:p.motif_length,plaintext_sha:sha(JSON.stringify(p.pt))};
   if(q.encrypt)Object.assign(out,cipher(p,q.m??8,q.trial));emit(out);
  }else if(mode==='equivalence'){
   const old=E.eyeVariant(q.trial),equal=old.status==='ok'&&JSON.stringify(old.pt)===JSON.stringify(p.pt);
   if(old.status==='ok'){
    R.eq(old.events.map(e=>[e.body,e.at,e.tokens]),p.events.map(e=>[e.body,e.at,e.tokens]));
    R.assert(equal,'non-boundary source mismatch');
   }
   emit({...q,old_status:old.status,equal,optional_count:p.optional_count,plaintext_sha:sha(JSON.stringify(p.pt))});
  }else{
   const z=cipher(p,q.m,q.trial),d=M.detectorFields(z.S),repeat=K.repeatMask(z.S,d.H);
   emit({...q,book:p.book,optional_count:p.optional_count,copies:p.events.length,...z,repeat_mask:repeat,passages:d.passages});
  }
  if(count%256===0)process.stderr.write(JSON.stringify({mode,done:count,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);
 fs.writeFileSync(dest+'.IO.json',JSON.stringify({mode,files:[...seen].map(s=>path.relative(ROOT,s)),packets:count},null,2)+'\n');
 console.log(JSON.stringify({mode,packets:count}));
}
if(require.main===module)run(process.argv[2],JSON.parse(fs.readFileSync(process.argv[3])),process.argv[4],+process.argv[5]);
module.exports={totalEye,cipher};
