'use strict';
const fs=require('fs'),w=require('./worker.cjs'),F=require('./factory.cjs');
const rows=fs.readFileSync(__dirname+'/generated/fixture.jsonl','utf8').trim().split('\n').map(JSON.parse);
let arms=0,chars=0,triggered=0;
for(const row of rows.filter(x=>!x.null&&x.cell==='baseline')){
 const k=row.key,A=k.read.length,N=k.deck.length,spare=Array.from({length:N},(_,i)=>i).find(p=>!k.read.includes(p));
 let loc=Array(N);k.deck.forEach((v,p)=>loc[v]=p);const inverses=k.actions.map(a=>{let z=Array(N);a.forEach((p,j)=>z[p]=j);return z});
 let h=Array(k.id.startsWith('LF')?k.H:0).fill(0),last=-1,pt=Array.from({length:120},(_,i)=>i%7===0?i%A:0);
 for(const x of pt){let sites=k.read.slice();if(last>=0&&sites.includes(loc[last])){triggered++;sites[sites.indexOf(loc[last])]=spare;}let g=h.reduce((a,b)=>a+b,0),ix=k.id.startsWith('LF')?((g-x)%A+A)%A:x;last=loc.indexOf(sites[ix]);loc=loc.map(p=>inverses[x][p]);if(h.length)h=h.slice(1).concat(x);}
 const out=w.physical(k,pt),eng=F.E.engine(k);F.eq(out,eng.codec(pt).out);F.eq(w.physical(k,out,true),pt);F.eq(w.physical(k,pt.slice(0,31)),out.slice(0,31));F.eq(w.physical(k,pt),w.physical(k,pt));if(out.some((x,i)=>i&&x===out[i-1]))throw Error('guard');arms++;chars+=pt.length;
}
if(!triggered)throw Error('no guard activation');console.log(JSON.stringify({arms,chars,guard_activations:triggered,prefix_causality:true,reset_repeat:true,independent_decode:true}));
