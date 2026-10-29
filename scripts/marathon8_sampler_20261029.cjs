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
module.exports={totalEye};
