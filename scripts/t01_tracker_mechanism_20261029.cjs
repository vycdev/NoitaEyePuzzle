// Supplied-key mechanism diagnostics, synthetic only.
const fs=require('fs');
const W=require('./mixing_dial_confirmation_20261029.cjs');
const E=require('./marathon7_encoders_20261029.cjs');
const T=require('./t01_tracker_followup_20261029.cjs');
const mod=x=>(x%83+83)%83;
const jobs=JSON.parse(fs.readFileSync(process.argv[2]));let result=[];
for(const trial of jobs){
 const p=W.totalEye(trial),z=T.packet('T01',trial),k=E.makeKey('T01',p.alphabet.length,trial);
 const inv=Array(83);k.lab.forEach((v,i)=>inv[v]=i);
 const phase=p.pt.map(s=>{let h=k.initial;return s.map(a=>{const old=h;h=mod(h+k.steps[a]);return old;});});
 let cyclic=0,trueCopy=0,cyclicTrue=0;const copies=[];
 for(const h of z.H){
  const deltas=new Set(h.arrows.map(([a,b])=>mod(inv[b]-inv[a])));
  const same=p.pt[h.i].slice(h.start,h.end).every((a,t)=>a===p.pt[h.j][h.other_start+t]);
  if(deltas.size===1)cyclic++;if(same){trueCopy++;if(deltas.size===1)cyclicTrue++;}
 }
 for(let i=0;i<p.events.length;i++)for(let j=i+1;j<p.events.length;j++){
  const a=p.events[i],b=p.events[j];if(a.body===b.body)continue;
  const L=a.tokens.length,delta=mod(phase[b.body][b.at]-phase[a.body][a.at]);
  const ok=Array.from({length:L},(_,t)=>mod(inv[z.S[b.body][b.at+t]]-inv[z.S[a.body][a.at+t]])===delta);
  let onset=null;for(let t=0;t<=L-8;t++)if(ok.slice(t).every(Boolean)){onset=t;break;}
  copies.push({length:L,offset:b.at-a.at,phase_delta:delta,onset,correct_positions:ok.filter(Boolean).length});
 }
 result.push({trial,passages:z.H.length,cyclic_passages:cyclic,exact_plaintext_passages:trueCopy,cyclic_exact_plaintext_passages:cyclicTrue,copies});
}
fs.writeFileSync(process.argv[3],JSON.stringify(result,null,2)+'\n',{flag:'wx'});
