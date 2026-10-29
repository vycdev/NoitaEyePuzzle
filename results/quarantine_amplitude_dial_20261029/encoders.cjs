'use strict';
// Step156: fixed keyed actions; no input reads. Gather convention new[j]=old[U[j]].
const E=require('./legacy_encoders.cjs'),crypto=require('crypto');
function rng(...x){let s=crypto.createHash('sha256').update(JSON.stringify([156000000,...x])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function lift(U,q,p){
 // Insert emitted card into FIFO, returning its oldest card to U's vacated site.
 const z=U.slice(),j=z.indexOf(p);z[j]=q[0];
 for(let i=0;i<3;i++)z[q[i]]=q[i+1];z[q[3]]=p;return z;
}
function erase(U,q){
 // Canonical restriction: delete FIFO sites from each permutation cycle.
 // No new random proposals, action rejection or resampling of the TC transcript.
 const excluded=new Set(q),z=E.ids(83);
 for(let j=0;j<83;j++)if(!excluded.has(j)){let p=U[j];while(excluded.has(p))p=U[p];z[j]=p;}
 return z;
}
function key(id,base,trial){
 if(id==='TB3')return {...E.key('BASE',base,trial),id:'TB3'};
 if(id.startsWith('QM')){
  const k=E.key('Q4',base,trial),count=Number(id.slice(2)),r=rng('QM-mixing',trial),active=k.F.filter(p=>!k.quarantine.includes(p));
  // Eight keyed pairs/class/letter drawn in a fixed order, then take a prefix.
  // This couples k=1,2,4,8 without changing any marginal or scoring a choice.
  const mixes=k.read.map(()=>[active,k.N].map(region=>E.ids(8).map(()=>{const x=r.below(region.length);let y=r.below(region.length-1);if(y>=x)y++;return [region[x],region[y]];})));
  k.id=id;k.mix_count=count;k.mixes=mixes;
  k.actions=k.read.map((p,a)=>{const U=k.activeS.slice();for(const pairs of mixes[a])for(const [x,y] of pairs.slice(0,count))[U[x],U[y]]=[U[y],U[x]];return lift(U,k.quarantine,p);});return k;
 }
 if(id==='QTC'){
  const k=E.key('BASE',base,trial);k.id=id;
  k.quarantine=E.shuffle(k.F.filter(p=>!k.read.includes(p)),rng('QTC-FIFO',trial)).slice(0,4);
  k.tc_actions=base.actions;k.actions=base.actions.map((U,a)=>lift(erase(U,k.quarantine),k.quarantine,k.read[a]));
  return k;
 }
 throw Error('unknown arm '+id);
}
function shuffled(k,trial){
 const pi=E.shuffle(E.ids(k.read.length),rng('alphabet-key-shuffle',trial)),z={...k,read:pi.map(i=>k.read[i]),actions:pi.map(i=>k.actions[i]),pairs:pi.map(i=>k.pairs[i]),shuffle_pi:pi};
 if(k.mixes)z.mixes=pi.map(i=>k.mixes[i]);if(k.tc_actions)z.tc_actions=pi.map(i=>k.tc_actions[i]);return z;
}
function codec(k,input,decode=false,trace=false){
 const z=E.codec(k,input,decode,trace);
 if(z.guards)throw Error('fixed-action guard fired');
 if(k.quarantine&&!decode)for(let t=0;t<z.out.length;t++)if(z.out.slice(Math.max(0,t-4),t).includes(z.out[t]))throw Error('FIFO gap');
 return z;
}
module.exports={rng,key,shuffled,codec,lift,erase};
