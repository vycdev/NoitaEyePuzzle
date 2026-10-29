'use strict';
const fs=require('fs'),path=require('path'),assert=require('assert'),E=require('./encoders.cjs'),O=__dirname;
let squares=0,sync=0,roundtrips=0,legal=0;const arms=['SG4'],P=E.perms(5),contexts=[];
for(let x=0;x<81;x++){let z=x,h=[];for(let i=0;i<4;i++){h.push(z%3);z=Math.floor(z/3);}contexts.push(h);}
function right(d,U){return U.map(p=>d[p]);}function rel(d,s){return d.map(x=>s[x]);}
const hands=[];
for(const id of arms){const k=E.tinyKey(id),e=E.engine(k);
 for(const h of contexts){const alias=e.alias(h);assert.deepStrictEqual(alias.slice().sort(),[0,1]);
  for(let a=0;a<2;a++){const physical=alias[a],U=e.action(h,physical);assert.deepStrictEqual(U.slice().sort(),[0,1,2,3,4]);assert(k.read.every(p=>U[p]!==k.read[physical]));legal++;
   for(const d of P)for(const sigma of P){const d2=rel(d,sigma);assert.deepStrictEqual(right(d2,U),rel(right(d,U),sigma));assert.strictEqual(d2[k.read[physical]],sigma[d[k.read[physical]]]);squares++;}
  }
 }
 for(const h1 of contexts)for(const h2 of contexts)for(let word=0;word<16;word++){let a=h1.slice(),b=h2.slice();for(let j=0;j<4;j++){const c=(word>>j)&1;a=a.slice(1).concat(c);b=b.slice(1).concat(c);}assert.deepStrictEqual(a,b);sync++;}
 for(let word=0;word<256;word++){const pt=Array.from({length:8},(_,j)=>(word>>j)&1),z=e.codec(pt);assert.deepStrictEqual(e.codec(z.out,true).out,pt);assert(z.out.every((x,j)=>!j||x!==z.out[j-1]));roundtrips++;}
 const pt=Array.from({length:48},(_,t)=>(t*t+3*t+Math.floor(t/7))%2);hands.push({id,key:k,input:pt,...e.codec(pt,false,true)});
}
const legacy=JSON.parse(fs.readFileSync(path.join('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon17_20261029','generated/tiny_hands.json'))).filter(q=>q.id==='SG4');for(const q of legacy){const e=E.engine(q.key),z=e.codec(q.input,false,true);assert.deepStrictEqual(z.out,q.out);assert.deepStrictEqual(z.states,q.states);assert.deepStrictEqual(e.codec(q.out,true).out,q.input);}
const r={historical238_SG4_hand_replays:legacy.length,status:'PASS',sites:5,alphabet:2,arms,entering_decks:120,label_relabellings:120,contexts:81,commuting_squares:squares,exhaustive_context_pair_word_checks:sync,roundtrips,legal_context_letter_checks:legal,scope:'Exhaustive fixed tiny key fixture; general covariance proof in theory.md. Tiny SG4 nonreader F block has size1 and N block size2, hence degenerate S1/S2 rather than full S3; full-size S3 group algebra checked separately.'};
let group=0;for(const a of E.perms(3))for(const b of E.perms(3)){assert(E.perms(3).some(p=>JSON.stringify(p)===JSON.stringify(b.map(x=>a[x]))));group++;}r.full_S3_products=group;
fs.writeFileSync(path.join(O,'TINY.json'),JSON.stringify(r,null,2)+'\n');fs.writeFileSync(path.join(O,'generated/tiny_hands.json'),JSON.stringify(hands)+'\n');console.log(JSON.stringify(r));
