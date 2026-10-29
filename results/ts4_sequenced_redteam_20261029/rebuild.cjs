'use strict';
const crypto = require('crypto');
const identity = n => Array.from({length:n}, (_,i)=>i);
function seeded(...tags) {
  let state = crypto.createHash('sha256').update(JSON.stringify([148000000,...tags])).digest().readUInt32LE(0);
  return n => { state=(state+0x6d2b79f5)|0; let x=Math.imul(state^(state>>>15),state|1); x=(x+Math.imul(x^(x>>>7),x|61))^x; return Math.floor(((x^(x>>>14))>>>0)*n/4294967296); };
}
function permute(values, next) { const a=values.slice(); for(let end=a.length-1;end>0;end--){let j=next(end+1),x=a[end];a[end]=a[j];a[j]=x;} return a; }
function construct(base,trial) {
 const next=seeded('extra-key','TS4',trial), F=base.regionF, fast=[];
 for(const unused of base.read){const mapping=identity(83), order=permute(F,next);F.forEach((site,i)=>{mapping[site]=order[i]});fast.push(mapping);}
 return {id:'TS4',deck:base.deck,read:base.read,actions:base.actions,S:base.S,pairs:base.pairs,F,N:base.regionN,fast};
}
function control(k,trial) { const pi=permute(identity(k.read.length),seeded('alphabet-key-shuffle','TS4',trial));return {...k,read:pi.map(i=>k.read[i]),actions:pi.map(i=>k.actions[i]),pairs:pi.map(i=>k.pairs[i]),shuffle_pi:pi,fast:pi.map(i=>k.fast[i])}; }
function encode(k, input, trace=false) {
 let deck=k.deck.slice(),hist=[],recent=[],guards=0;const out=[],states=[];
 for(let t=0;t<input.length;t++){
  let sites=k.read.slice();for(const a of hist)sites=sites.map(p=>k.fast[a][p]);
  const banned=recent.slice(-1);
  for(const c of banned){let p=deck.indexOf(c);if(sites.includes(p)){let j=identity(83).find(x=>!sites.includes(x)&&!banned.includes(deck[x]));[deck[p],deck[j]]=[deck[j],deck[p]];guards++;}}
  const a=input[t],c=deck[sites[a]];if(trace)states.push({t,a,c,sites,deck:deck.slice(),pending:Array(4).fill(-1),history:hist.slice()});out.push(c);
  deck=k.actions[a].map(p=>deck[p]);hist.push(a);if(hist.length>4)hist.shift();recent.push(c);if(recent.length>4)recent.shift();
 }
 return {out,guards,...(trace?{states}:{})};
}
function decode(k,input){
 let locations=Array(83);k.deck.forEach((label,site)=>locations[label]=site);let hist=[],last=null,guards=0,out=[];
 for(const label of input){let bank=k.read.map(site=>hist.reduce((p,a)=>k.fast[a][p],site));if(last!==null&&bank.includes(locations[last])){let used=new Set(bank);let occupied=new Set([locations[last]]);let free=identity(83).find(p=>!used.has(p)&&!occupied.has(p));let displaced=locations.indexOf(free);locations[displaced]=locations[last];locations[last]=free;guards++;}
 let a=bank.indexOf(locations[label]);if(a<0)throw Error('label not in bank');out.push(a);let inverse=Array(83);k.actions[a].forEach((old,newsite)=>inverse[old]=newsite);locations=locations.map(p=>inverse[p]);hist.push(a);if(hist.length>4)hist.shift();last=label;
 }
 return {out,guards};
}
module.exports={seeded,permute,construct,control,encode,decode};
