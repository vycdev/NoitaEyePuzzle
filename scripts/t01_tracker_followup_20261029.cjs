// Synthetic-only T01 ablations. Historical sources are imported unchanged.
'use strict';
const fs=require('fs'),crypto=require('crypto');
const W=require('./mixing_dial_confirmation_20261029.cjs');
const R=require('./related_text_models_20261025.cjs');
const E=require('./marathon7_encoders_20261029.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
const mod=x=>(x%83+83)%83;
const variants=['T_v2','T_v4','T01','T_v16','T_no_steal','T_no_amp','T_no_space'];
function tracker(k,input,id,decode=false){
 const V=({'T_v2':2,'T_v4':4,'T_v16':16})[id]||8,A=k.A;
 const pri=Array(83);k.priority.forEach((x,i)=>pri[x]=i);
 let voices=Array.from({length:V},(_,i)=>({pitch:k.notes[i%A],age:i,amp:1}));
 let h=k.initial,prev=-1,t=0,out=[];
 for(const value of input){
  const energy=Array.from({length:83},(_,x)=>voices.reduce((s,v)=>s+(id==='T_no_amp'?1:v.amp+1)*(41-Math.min(mod(x-v.pitch),mod(v.pitch-x))),0));
  const contacts=Array.from({length:83},(_,i)=>i).sort((a,b)=>energy[b]-energy[a]||pri[a]-pri[b]);
  const pool=contacts.map(x=>k.lab[mod(x+h)]).filter(x=>x!==prev);
  const a=decode?pool.slice(0,A).indexOf(value):value;
  if(a<0)throw Error('outside supplied bank');const y=pool[a];out.push(decode?a:y);
  voices.forEach(v=>v.age++);
  const release=a===A-1&&id!=='T_no_space';
  const i=release&&id!=='T_no_steal'?voices.reduce((best,v,j)=>v.age>voices[best].age?j:best,0):t%V;
  voices[i]={pitch:k.notes[a],age:0,amp:release?0:1+a%7};
  h=mod(h+k.steps[a]);prev=y;t++;
 }
 return out;
}
function packet(id,trial){
 const p=W.totalEye(trial);let z;
 if(id==='full'||id==='m8'||id==='shuffled'){
  z=W.cipher(p,id==='m8'?8:'full',trial);
  if(id==='shuffled'){const r=R.A.rng(202610299003+trial*173);z.S=z.S.map(s=>R.shuffle(s,r));}
 }else if(id==='G02')z=E.encode(id,p,trial);
 else{
  const k=E.makeKey('T01',p.alphabet.length,trial);
  const S=p.pt.map(s=>tracker(k,s,id));
  S.forEach((s,i)=>R.eq(tracker(k,s,id,true),p.pt[i]));
  if(id==='T01')S.forEach((s,i)=>R.eq(E.codec(k,p.pt[i]),s));
  z={S,key_hash:crypto.createHash('sha256').update(JSON.stringify(k)).digest('hex')};
 }
 const H=D.detect(z.S).canonical;
 return {id,trial,book:p.book,language:trial%9<3?'en':'fi',S:z.S,H,roundtrip:id!=='shuffled',key_hash:z.key_hash,source_sha:crypto.createHash('sha256').update(JSON.stringify(p.pt)).digest('hex')};
}
function main(){const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');
 for(let j=0;j<jobs.length;j++){
  if(Date.now()/1000>=+process.argv[4])throw Error('stage deadline');
  const q=jobs[j];fs.writeSync(fd,JSON.stringify(packet(q.id,q.trial))+'\n');
  if(j%32===0)process.stderr.write(JSON.stringify({done:j,total:jobs.length})+'\n');
 }fs.closeSync(fd);
}
module.exports={tracker,packet,variants};if(require.main===module)main();
