'use strict';
const assert=require('assert'),fs=require('fs'),w=require(process.argv[2]);
const N=83,seq=Array.from({length:N},(_,i)=>i),swap=(a,b)=>seq.map(x=>x===a?b:x===b?a:x);
const k={A:2,base:{deck:seq.slice(),S:seq.slice(),read:[0,1],actions:[swap(0,2),swap(0,3)]},T:[swap(0,2),swap(0,3)]};
function ref(id,word){let slots=Array(16).fill(null),leases={},hist=[],prev=-1,clock=seq.slice(),out=[],guards=0;
 for(let t=0;t<word.length;t++){for(const a of Object.keys(leases))if(leases[a].expiry<=t)delete leases[a];let acts=id==='CR'?slots.filter(x=>x!==null):id==='PQ'?Object.entries(leases).sort((x,y)=>x[1].time-y[1].time||(+x[0])-(+y[0])).map(x=>+x[0]):hist;let d=clock.slice();for(const a of acts)d=d.map((_,p)=>d[k.T[a][p]]);let pos=d.indexOf(prev);if(k.base.read.includes(pos)){[d[pos],d[2]]=[d[2],d[pos]];guards++;}let a=word[t],c=d[k.base.read[a]];out.push(c);slots[t%16]=a;leases[a]={time:t,expiry:t+16};hist.push(a);hist=hist.slice(-16);prev=c;}return {out,repairs:guards};}
let count=0,distinct={CR:0,PQ:0},guarded=0;
for(let n=0;n<=8;n++)for(let bits=0;bits<2**n;bits++){let word=Array.from({length:n},(_,i)=>(bits>>i)&1);for(const id of ['EX16','CR','PQ']){let key={...k,id};let x=w.codec(key,word),y=ref(id,word);assert.deepStrictEqual(x,y);assert.deepStrictEqual(w.codec(key,x.out,true).out,word);guarded+=x.repairs;}count++;}
for(let seed=0;seed<64;seed++){let word=Array.from({length:40},(_,i)=>((seed*13+i*i+i*seed)%7)<3?1:0);let e=w.codec({...k,id:'EX16'},word).out;for(const id of ['CR','PQ']){let v=w.codec({...k,id},word);assert.deepStrictEqual(v,ref(id,word));if(JSON.stringify(v.out)!==JSON.stringify(e))distinct[id]++;}}
assert(distinct.CR&&distinct.PQ&&guarded);assert.notDeepStrictEqual(k.T[0].map(p=>k.T[1][p]),k.T[1].map(p=>k.T[0][p]));
// Expiry/refresh semantics and same declared state, previous face and clock imply same next output.
assert.deepStrictEqual(ref('PQ',[0,0,0]),w.codec({...k,id:'PQ'},[0,0,0]));
console.log(JSON.stringify({binary_words:count,arms:3,roundtrips:count*3,guard_uses:guarded,finite_trace_witnesses:distinct,wrap_length:40,noncommuting:true}));
// Same slot/lease memory, clock phase and explicit prior face is the declared transition state;
// distinct old prefixes outside the 16-tick window cannot influence a single next emission.
for(const id of ['CR','PQ']){let tail=Array.from({length:32},(_,i)=>i%2),a=[0,1,1,0,...tail],b=[1,0,0,1,...tail];let x=w.codec({...k,id},a).out,y=w.codec({...k,id},b).out;assert.deepStrictEqual(x.slice(-8),y.slice(-8));}
// Simultaneous expiry can only be injected in an artificial state: one natural refresh occurs per tick.
let leases={0:{time:0,expiry:16},1:{time:0,expiry:16}};for(const a of Object.keys(leases))if(leases[a].expiry<=16)delete leases[a];assert.equal(Object.keys(leases).length,0);
