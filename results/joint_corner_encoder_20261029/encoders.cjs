'use strict';
const path=require('path'),crypto=require('crypto'),E=require('../marathon16_20261029/encoders.cjs');
const ids=E.ids,sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function gates(A,trial){return ids((A+1)**2).sort((x,y)=>sha([229000000,'gate',trial,x]).localeCompare(sha([229000000,'gate',trial,y]))||x-y).slice(0,Math.floor((A+1)**2/2)).sort((a,b)=>a-b);}
function key(id,base,trial){
 if(id==='TB3')return {...base,id:'TB3',H:0};
 const k=E.key('DP2',base,trial);
 return id==='DP2'?k:{...k,id:'GX',tc_actions:base.actions,gate_dp:gates(base.read.length,trial)};
}
function shuffled(k,trial){
 if(k.id==='GX')return {...k,pi:E.shuffle(ids(k.read.length),E.rng('null',trial))};
 return E.shuffled(k,trial);
}
function engine(k){
 if(k.id!=='GX')return E.engine(k);
 const dp=E.engine({...k,id:'DP2'}),A=k.read.length,gate=new Set(k.gate_dp);let dpTicks=0,tcTicks=0;
 function action(h,a){if(gate.has(h[0]*(A+1)+h[1])){dpTicks++;return dp.action(h,a);}tcTicks++;return k.tc_actions[a];}
 function codec(input,decode=false,trace=false,start=null){
  let deck=start?start.deck.slice():k.deck.slice(),h=start?start.h.slice():[A,A];const out=[],states=[],pi=k.pi||ids(A);
  for(let t=0;t<input.length;t++){
   const a=decode?pi.findIndex(p=>deck[k.read[p]]===input[t]):input[t];if(a<0||a>=A)throw Error('decode');
   const physical=pi[a],c=deck[k.read[physical]],U=action(h,physical);
   if(trace)states.push({t,a,c,h:h.slice(),deck:deck.slice(),U:U.slice()});
   if(!decode&&t&&c===out[t-1])throw Error('double');out.push(decode?a:c);deck=U.map(p=>deck[p]);h=[h[1],physical];
  }return {out,states,end:{deck,h},guards:0};
 }
 return {action,codec,effort:()=>({...dp.effort(),dp_ticks:dpTicks,tc_ticks:tcTicks,dp_contexts:k.gate_dp.length,total_contexts:(A+1)**2})};
}
function tinyKey(id){
 const base={deck:[2,4,0,1,3],read:[0,2],regionF:[0,1,2],regionN:[3,4],actions:[[1,0,3,2,4],[1,0,3,2,4]]};
 return key(id,base,214001000);
}
module.exports={key,shuffled,engine,tinyKey,ids};
