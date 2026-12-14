'use strict';
// Invoke the real October key generator with the batch rounded index source.
const H = require('../../near_class_hybrid_20261025.cjs');
const R = require('../../related_text_models_20261025.cjs');
const keys=[];
for (const n of [27,30]) {
  for (const fam of ['shared_1','swap1_50']) {
    let count=0,x=234899046;
    const k=H.key(fam,n,{below(size) {
      x=x*16807%2147483647;
      count++;
      return Math.round((size-1)*x/2147483647);
    }},{});
    const rows=k.actions||k.classes.map(i=>k.shuffles[i]);
    const pt=R.ids(n).flatMap(a=>R.ids(n).flatMap(b=>[a,b]));
    const ct=H.encode(k,pt);
    R.eq(H.decode(k,ct),pt);
    keys.push({fam,n,count,deck:k.deck,read:k.read,rows,ct,state:x});
  }
}
process.stdout.write(JSON.stringify(keys));
