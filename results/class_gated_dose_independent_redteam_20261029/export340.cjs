'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'), seen=new Set(), readFile=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){let x=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_INPUT|EYE_REPEAT_MAP|\/MAPS\.json|\/dose_family|\/327/.test(x))throw Error('forbidden input '+x);seen.add(x);}return readFile.call(this,p,...args);};
const source=require('./source340.cjs'),tc=require('./tc109.cjs');
// The producer uses only the pinned historical key factory and the 304 null draw;
// emission, detection, verification and measurement are independently implemented.
const factory=require('../marathon20_mergeable_decks_20261029/encoders.cjs');
const nulls=require('./null340.cjs');
const core=require('../marathon18_late_resync_20261029/encoders.cjs');
const gates=JSON.parse(fs.readFileSync(ROOT+'/results/class_gated_dose_20261029/GATES.json'));
function keyed(id,base,trial){
 if(id==='K0'||id==='LF4')return factory.key(id,base,trial);
 const k=factory.key('CG8',base,trial), full=core.key('RA12',base,trial), gate=gates.books[trial%9].gates[id];
 k.id=id;k.gate=gate;k.guard_universally_inactive=false;k.guard_policy='ephemeral previous-face exclusion; shared S may require guard';
 k.actions=full.actions.map((u,a)=>gate.includes(a)?u:base.S.slice());return k;
}
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function lcp(a,b){let i=0;while(i<a.length&&i<b.length&&a[i]===b[i])i++;return i;}
function blocks(S){
 const cuts=S.map((s,i)=>Math.max(0,...S.slice(0,i).map(z=>lcp(s,z))));let out=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let delta=1-S[i].length;delta<S[j].length;delta++){
  const lo=Math.max(cuts[i],cuts[j]-delta,0,-delta),hi=Math.min(S[i].length,S[j].length-delta);let prev=-1;
  for(let s=lo;s+24<=hi;s++){
   let f=new Map(),g=new Map(),e=s,ident=0;
   while(e<hi){const a=S[i][e],b=S[j][e+delta];if((f.has(a)&&f.get(a)!==b)||(g.has(b)&&g.get(b)!==a))break;f.set(a,b);g.set(b,a);ident+=a===b;e++;}
   if(e>prev&&e-s>=24&&4*ident<=e-s&&e-s-f.size>=3)out.push({i,j,start:s,end:e,other_start:s+delta,other_end:e+delta,offset:delta,length:e-s,strength:e-s-f.size,distinct:f.size,literal_equalities:ident,arrows:[...f].sort((a,b)=>a[0]-b[0])});
   prev=e;
  }
 }
 return out;
}
function enc(k,word){let deck=k.deck.slice(),last=-1,h=[0,0,0],out=[],guard=0;
 const A=k.read.length, spare=Array.from({length:deck.length},(_,i)=>i).find(i=>!k.read.includes(i));
 for(const a of word){let sites=k.read.slice();if(k.id==='LF4')sites=sites.map((_,i)=>k.read[((h.reduce((x,y)=>x+y,0)-i)%A+A)%A]);
  let c=deck[sites[a]],loc=deck.indexOf(last);if(sites.includes(loc)){guard++;if(loc===sites[a])c=deck[spare];}
  if(c===last)throw Error('double');out.push(c);last=c;deck=k.actions[a].map(p=>deck[p]);if(k.id==='LF4')h=[h[1],h[2],a];
 }return {out,guards:guard};
}
const [jobsPath,dest]=process.argv.slice(2);const jobs=JSON.parse(fs.readFileSync(jobsPath)),fd=fs.openSync(dest,'wx');let prev,base;
for(const job of jobs){
 if(prev!==job.trial){const q={id:'TB3',trial:job.trial,source_trial:job.trial,key_trial:job.trial,m:16,level:3,c:.015673386,stage:job.stage};const p=source.editedSource(q);base={p,key:tc.makeKey({...q,trial:q.key_trial},p.alphabet.length)};prev=job.trial;}
 const k=keyed(job.id,base.key,job.trial),out=base.p.pt.map(seq=>enc(k,seq)),S=out.map(x=>x.out),H=blocks(S);
 const z={...job,S,pt:base.p.pt,key:k,H,trace:out.map(x=>({guards:x.guards})),language:job.trial%9<3?'en':'fi',book:base.p.book,source_hash:sha(base.p.pt),base_key_hash:sha(base.key),key_hash:sha(k),edits:base.p.edits,structural_attempts:base.p.structural_attempts};
 fs.writeSync(fd,JSON.stringify(z)+'\n');
 if(job.make_null){const v=nulls.draw(z);fs.writeSync(fd,JSON.stringify({...job,id:job.id+'_NULL',parent_id:job.id,control:true,S:v.S,H:blocks(v.S),language:z.language,book:z.book,source_hash:z.source_hash,null_receipt:v.null_receipt})+'\n');}
}
fs.closeSync(fd);fs.writeFileSync(dest+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
