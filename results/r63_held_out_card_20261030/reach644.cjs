'use strict';
// Existence construction only. Source is stated explicitly, never an Eye array.
const fs=require('fs'),W=require('./worker621.cjs');
const out=process.argv[2],base=644400000,n=128,records=[];
for(let j=0;j<n;j++){
  const t=base+j,{base:b,core}=W.base(t,'mechanical_reach');
  const A=b.key.read.length,left=b.pt[0].slice(0,49),right=left.slice();
  // Preserve the24-symbol public-source opening. On each unequal block use the
  // other public-source body's letter when different, otherwise its next letter.
  const changes=[];
  for(const k of [0,1,2,3,8,9,10,11]){
    const at=24+k,proposal=b.pt[1][at];right[at]=proposal===left[at]?(proposal+1)%A:proposal;
    changes.push({at,from:left[at],to:right[at],fallback:proposal===left[at]});
  }
  const lk=W.key('R_6_3',core,A,t),rk=W.key('R_6_3',core,A,t+100000);
  const identity=Array.from({length:83},(_,i)=>i);
  records.push({trial:t,book:b.book,alphabet_size:A,left,right,changes,
    left_key:lk,right_key:rk,left_path:W.M.codec({...lk,deck:identity},left).out,
    right_path:W.M.codec({...rk,deck:identity},right).out});
}
fs.writeFileSync(out,JSON.stringify(records)+'\n');
