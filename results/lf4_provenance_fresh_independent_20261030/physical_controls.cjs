'use strict';
// Independent physical replay development control; no study data or Eye inputs.
const fs=require('fs'),path=require('path'),assert=require('assert');
const root=path.resolve(__dirname,'../..'), allowed=new Set(JSON.parse(fs.readFileSync(path.join(__dirname,'ALLOWLIST.json'))).paths.map(p=>path.resolve(root,p)));
const original=fs.readFileSync;
fs.readFileSync=function(p,...a){if(typeof p==='string'){let f=path.resolve(p);const other='/Users/vycdev/code/NoitaEyePuzzle/';if(f.startsWith(other))f=path.resolve(root,f.slice(other.length));if(!allowed.has(f))throw Error('read outside allowlist: '+p);}return original.call(this,p,...a)};
const TC=require('../marathon18_late_resync_20261029/tc109.cjs');
const LF=require('../lf_family_joint_card_20261029/encoders.cjs');
const SP=require('../sparse_delay_chart_20261029/encoders.cjs');
function replay(k,values,decode){
 const n=k.deck.length,A=k.read.length,spare=Array.from({length:n},(_,i)=>i).find(i=>!k.read.includes(i));
 let deck=k.deck.slice(),history=k.id==='K0'?Array(12).fill(A):Array(3).fill(0),previous=-1;
 const output=[],states=[];
 for(const v of values){
  const offset=k.id==='K0'?0:history.reduce((a,b)=>a+b,0);
  const raw=k.read.map((_,a)=>k.id==='K0'?k.read[a]:k.read[((offset-a)%A+A)%A]);
  const pos=deck.indexOf(previous), bank=raw.includes(pos);
  const eff=raw.map(p=>bank&&p===pos?spare:p);
  const a=decode?eff.findIndex(p=>deck[p]===v):v;
  assert(a>=0&&a<A);const c=deck[eff[a]];assert(c!==previous);
  states.push({deck:deck.slice(),history:history.slice(),previous,raw:raw[a],effective:eff[a],bank,redirect:raw[a]!==eff[a],output:c});
  output.push(decode?a:c);deck=k.actions[a].map(p=>deck[p]);previous=c;
  history=history.concat(a).slice(k.id==='K0'?-12:-3);
 }
 return {output,states};
}
let cases=0,ticks=0,bank=0,redirect=0;
for(let trial=361000000;trial<361000016;trial++){
 const A=trial%2?30:27, base=TC.makeKey({m:16,level:3,c:.015673386,trial},A);
 const k=LF.key('K0',base,trial), l=LF.key('LF4',base,trial);
 assert.deepStrictEqual(k.actions,l.actions);assert.deepStrictEqual(k.deck,l.deck);
 const input=Array.from({length:170},(_,i)=>(i*i+trial+Math.floor(i/7))%A);
 let paired=[];
 for(const key of [k,l]){
  const r=replay(key,input,false),d=replay(key,r.output,true);
  assert.deepStrictEqual(d.output,input);assert.deepStrictEqual(d.states,r.states);
  const engine=key.id==='K0'?SP.engine(key):LF.engine(key);
  assert.deepStrictEqual(engine.codec(input).out,r.output);
  assert.deepStrictEqual(engine.codec(r.output,true).out,input);
  for(const s of r.states){bank+=s.bank;redirect+=s.redirect;} ticks+=r.states.length;paired.push(r);cases++;
 }
 paired[0].states.forEach((s,i)=>assert.deepStrictEqual(s.deck,paired[1].states[i].deck));
 assert.deepStrictEqual(paired[0].states[0].history,Array(12).fill(A));
 assert.deepStrictEqual(paired[1].states[0].history,[0,0,0]);
}
process.stdout.write(JSON.stringify({status:'PASS',scope:'development physical carrier only; not pilot or full controls',trials:16,packets:cases,ticks,bank,redirect,paired_decks_equal:true,engine_agreement:true,inverse_roundtrip:true,history_initialization:true})+'\n');
