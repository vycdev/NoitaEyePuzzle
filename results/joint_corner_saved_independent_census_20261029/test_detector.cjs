'use strict';
const assert=require('assert'),{detect}=require('./detector.cjs');
let a=Array.from({length:40},(_,i)=>i%9), b=a.map(x=>(x+10)%83);
let H=detect([a,b]).hits;assert(H.some(x=>x.start===0&&x.other_start===0&&x.length===40));
b[25]=82;H=detect([a,b]).hits;assert(!H.some(x=>x.start===0&&x.other_start===0&&x.length===40));
console.log('PASS: legal relabelled repetition and broken bijection');
