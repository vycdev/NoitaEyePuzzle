'use strict';
// Independent inverse-action, label-to-position replay. No Python cipher import.
const fs = require('fs');
const path = require('path');
const root = __dirname;
const load = name => JSON.parse(fs.readFileSync(path.join(root, name), 'utf8'));
const check = (condition, description) => { if (!condition) throw Error(description); };
const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);
function legal(k) {
  const sites = Array.from({length:k.n}, (_, i) => i);
  check(eq([...k.S].sort((a,b)=>a-b), sites), 'S bijection');
  check(new Set(k.read).size === k.a, 'reader injection');
  const inv = [];
  for (let a=0; a<k.a; ++a) {
    const U = [...k.S];
    check(k.pairs[a].length === k.m, 'factor count');
    for (const [x,y] of k.pairs[a]) {
      check(x !== y && x>=0 && y>=0 && x<k.n && y<k.n, 'factor domain');
      [U[x], U[y]] = [U[y], U[x]];
    }
    check(eq(U,k.actions[a]), 'factor replay');
    check(k.read.every(r=>U[r]!==k.read[a]), 'no-double');
    const I = Array(k.n);
    U.forEach((y,x)=>I[y]=x); inv.push(I);
  }
  return inv;
}
function decode(k, ct, inv) {
  const result = [];
  for (const row of ct) {
    let pos = Array.from({length:k.n}, (_,i)=>i); const text=[];
    for (const label of row) {
      const a = k.read.indexOf(pos[label]);
      if (a < 0) return null;
      text.push(a); pos = pos.map(p=>inv[a][p]);
    }
    result.push(text);
  }
  return result;
}
function encode(k, pt, inv) {
  return pt.map(row => {
    let pos = Array.from({length:k.n}, (_,i)=>i); const ct=[];
    for (const a of row) {
      ct.push(pos.indexOf(k.read[a])); pos=pos.map(p=>inv[a][p]);
    }
    return ct;
  });
}
let controls=0, full=0, invalid=0, characters=0, same=0;
const calibration=load('CALIBRATION.json');
const controlRows=load('CALIBRATION_CONTROLS.json').rows;
for (const item of calibration.cases) {
  const id=item.case;
  const packet=load(`generated/calibration/input_${id}.json`);
  const answer=load(`generated/calibration/answer_${id}.json`);
  const trueInv=legal(answer.key);
  check(eq(encode(answer.key,answer.plaintext,trueInv),packet.ciphertext), 'true physical replay');
  check(eq(decode(answer.key,packet.ciphertext,trueInv),answer.plaintext), 'true inverse decode');
  characters+=answer.plaintext.flat().length;
  const keys=load(`generated/calibration/wrong_keys_${id}.json`);
  keys.forEach((key,ordinal)=>{
    ++controls;
    const inv=legal(key), pt=decode(key,packet.ciphertext,inv);
    const row=controlRows.find(r=>r.case===id && r.ordinal===ordinal);
    check(Boolean(pt)===row.full_decode, 'hard decode agreement');
    if (!pt) { ++invalid; return; }
    check(eq(encode(key,pt,inv),packet.ciphertext), 'wrong-key complete replay');
    ++full; characters+=pt.flat().length;
    const identical=eq(pt,answer.plaintext);
    check(identical===row.same_plaintext, 'same-text agreement');
    same+=Number(identical);
  });
}
const result={verdict:'PASS', controls, complete_wrong_key_reencryptions:full,
  incomplete_wrong_key_decodes:invalid, supplied_true_packets:8,
  physically_reencrypted_characters:characters, identical_plaintext_alternatives:same,
  implementation:'independent JavaScript inverse-action label-to-position replay'};
fs.writeFileSync(path.join(root,'INDEPENDENT_REPLAY.json'),JSON.stringify(result,null,2)+'\n');
console.log(JSON.stringify(result));
