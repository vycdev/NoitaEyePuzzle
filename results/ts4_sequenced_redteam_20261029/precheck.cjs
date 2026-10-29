'use strict';
const fs=require('fs'), assert=require('assert'), path=require('path');
const R=require('./rebuild.cjs');
const base='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029';
const W=require(base+'/worker.cjs'), TC=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/worker.cjs');
const eq=(a,b)=>assert.deepStrictEqual(a,b);
const hand=JSON.parse(fs.readFileSync(base+'/HAND_TS4.json'));let z=R.encode(hand.key,hand.input,true);eq(z.out,hand.output);eq(z.guards,hand.guards);eq(z.states,hand.states);eq(R.decode(hand.key,hand.output).out,hand.input);
let checks=[];
for(const [stage,n] of [['pilot',4],['confirm',8]]) {
 const rows=fs.readFileSync(base+'/generated/'+stage+'_packets.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(q=>q.id==='TS4'&&!q.control).slice(0,n);
 assert.equal(rows.length,n);
 for(const q of rows){let p=W.source(q.trial),baseKey=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},p.alphabet.length),k=R.construct(baseKey,q.trial);eq(k,q.key);eq(p.pt,q.pt);eq(p.edits,q.edits);eq(p.attempts,q.structural_attempts);eq(p.book,q.book);
  const enc=p.pt.map(input=>R.encode(k,input));eq(enc.map(x=>x.out),q.S);eq(enc.map(x=>({guards:x.guards})),q.trace);q.S.forEach((s,i)=>eq(R.decode(k,s).out,q.pt[i]));checks.push({stage,trial:q.trial,source_key_cipher_guard_roundtrip:true});
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify({hand:true,checks,loaded_modules:Object.keys(require.cache).sort()},null,2)+'\n');
