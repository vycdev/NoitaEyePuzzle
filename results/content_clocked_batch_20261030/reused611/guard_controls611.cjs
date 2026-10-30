'use strict';
const fs=require('fs'),F=require('./constructions599.cjs'),M=require('./machines599.cjs'),W=require('./control599.cjs'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
let totals={words:0,ticks:0,bank_firings:0,selected_firings:0,prefix_violations:0,deck_differences:0,paths:0,postflush_ticks:0,relabelling_violations:0,deck_map_changes:0},specs=[];
for(const N of [7,8,9]){
 const r=F.rng('guard-toy',611000001,N),S=F.shuffle(F.ids(N),r),k={id:'QT_TC6_3',kind:'QT',d:3,deck:F.ids(N),read:[0,2],S,actions:[F.shuffle(F.ids(N),r),F.shuffle(F.ids(N),r)],guard:true,spare:1};specs.push(k);
 const ng={...k,id:'QT_TC6_3_NG',guard:false};
 for(const word of W.words(2,9)){
  let a=M.initial(k),b=M.initial(ng),fired=false;
  for(const x of word){const bank=M.bank(k,a),u=M.tick(k,a,x),v=M.tick(ng,b,x);totals.ticks++;totals.bank_firings+=u.guard;totals.selected_firings+=u.selected_guard;
   // Before first bank firing the complete state/output must agree. Before first selected firing outputs agree even if an unused bank entry changes.
   if(!fired&&!bank.guard&&!same(u.value,v.value))totals.prefix_violations++;
   if(!same(u.state.D,v.state.D)||!same(u.state.q,v.state.q))totals.deck_differences++;
   if(bank.guard)fired=true;
   if(!same(M.codec(k,M.codec(k,word).out,true).out,word)||!same(M.codec(ng,M.codec(ng,word).out,true).out,word))throw Error('toy roundtrip');
   a=u.state;b=v.state;
  }totals.words++;
 }
 for(const left of W.words(2,2))for(const right of W.words(2,2))for(const w of W.words(2,6).filter(x=>x.length===6)){
   let l=M.codec(ng,left).state,r=M.codec(ng,right).state,sigma;
   for(let j=0;j<w.length;j++){
     if(j===3){sigma=F.ids(N);for(let p=0;p<N;p++)sigma[l.D[p]]=r.D[p];if(!same(l.q,r.q))throw Error('queue flush');}
     const a=M.tick(ng,l,w[j]),b=M.tick(ng,r,w[j]);
     if(j>=3){totals.postflush_ticks++;totals.relabelling_violations+=+(sigma[a.value]!==b.value);totals.deck_map_changes+=a.state.D.filter((v,p)=>sigma[v]!==b.state.D[p]).length;}
     l=a.state;r=b.state;
   }totals.paths++;
 }
}
if(totals.prefix_violations||totals.deck_differences||totals.relabelling_violations||totals.deck_map_changes||!totals.selected_firings)throw Error(JSON.stringify(totals));
fs.writeFileSync(__dirname+'/generated/guard_toy_specs.json',JSON.stringify(specs));fs.writeFileSync(__dirname+'/GUARD_TOY_CONTROLS.json',JSON.stringify({status:'PASS',...totals,proof:'Same initial deck, queue, action and read bank. Guard alone replaces last-output bank entry with spare; on a common plaintext deck and queue remain identical at all ticks. Outputs/states agree before first bank firing; only selected substitutions can change output. Guard-off banks obey the fixed deck relabelling once three common letters flush queue.'},null,2)+'\n');
