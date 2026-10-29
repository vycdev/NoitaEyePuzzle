'use strict';
const fs=require('fs'),w=require(process.argv[2]);
const row=JSON.parse(fs.readFileSync(process.argv[3],'utf8').split('\n')[0]);const k=w.key('LR16',row.key.A,row.trial),read=k.base.read;
function trace(seq,mode){let clock=k.base.deck.slice(),slots=Array(16).fill(null),last=-1,out=[],events=[];
 for(let t=0;t<seq.length;t++){
  slots=slots.map(x=>x&&x.exp<=t?null:x);let d=clock.slice();let live=slots.filter(Boolean).sort((a,b)=>a.time-b.time||a.slot-b.slot);
  if(mode==='CR')live=slots.filter(Boolean);for(const x of live)d=k.T[x.a].map(p=>d[p]);
  let p=d.indexOf(last),g=0;if(read.includes(p)){let q=0;while(read.includes(q))q++;[d[p],d[q]]=[d[q],d[p]];g=1;}
  const a=seq[t],c=d[read[a]],slot=mode==='CR'?t%16:mode==='PQ'?a:a%16;
  if(mode==='PQ' && slots.length<k.A) slots.length=k.A;
  const old=slots[slot];events.push({t,a,slot,old:old?old.a:null,live:live.map(x=>x.a),guard:g,c});slots[slot]={a,time:t,exp:t+16,slot};clock=k.base.S.map(p=>clock[p]);out.push(c);last=c;
 }return {out,events};}
const seq=[0,16,0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,17,18,k.A-1,k.A-1,0];
const l=trace(seq,'LR');if(JSON.stringify(l.out)!==JSON.stringify(w.codec(k,seq).out))throw Error('trace mismatch');if(l.events[1].old!==0||l.events[2].old!==16||!l.events.some(x=>x.guard)||l.out.some((x,i)=>i&&x===l.out[i-1]))throw Error('full fixture');
let differences={};for(const mode of ['PQ','CR']){const z=trace(seq,mode);differences[mode]=l.out.findIndex((v,i)=>v!==z.out[i]);if(differences[mode]<0)throw Error('alias '+mode);}
const ex=w.codec({...k,id:'EX16'},seq).out;differences.EX16=l.out.findIndex((v,i)=>v!==ex[i]);if(differences.EX16<0)throw Error('EX alias');
// Tiny independent token-state oracle: recompute last two ticks from the full prefix,
// versus incrementally maintaining addressed slots. Exhaust all ternary words through length 8.
let words=0;function visit(seq){let slots=[null,null];for(let t=0;t<=seq.length;t++){
 const expected={};for(let j=Math.max(0,t-1);j<t;j++)expected[seq[j]%2]={a:seq[j],time:j,exp:j+2};
 slots=slots.map(v=>v&&v.exp<=t?null:v);let got=slots.filter(Boolean).map(v=>[v.a,v.time]);let want=Object.values(expected).sort((a,b)=>a.time-b.time).map(v=>[v.a,v.time]);got.sort((a,b)=>a[1]-b[1]);if(JSON.stringify(got)!==JSON.stringify(want))throw Error('tiny state');
 if(t<seq.length)slots[seq[t]%2]={a:seq[t],time:t,exp:t+2};}words++;if(seq.length<8)for(let a=0;a<3;a++)visit([...seq,a]);}visit([]);
const expiry=trace([0,...Array(15).fill(1),2],'LR');if(expiry.events[16].live.includes(0))throw Error('expiry boundary');
console.log(JSON.stringify({words,tiny_horizon:2,collision:l.events.slice(0,3),expiry_at_16:expiry.events[16],differences,guard_events:l.events.filter(x=>x.guard).length,repeated_space:true,full_trace:l.events}));
