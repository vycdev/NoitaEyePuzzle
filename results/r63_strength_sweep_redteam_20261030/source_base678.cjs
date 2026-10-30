'use strict';
const fs=require('fs'),path=require('path');
const dir=path.join(__dirname,'generated/closure/reused611/vendor/scripts');
const Q=require(path.join(dir,'s2_robust_null_20261029.cjs'));
const B=require(path.join(dir,'repetition_structure_20261029.cjs'));
const ids=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));const books=B.load();
const out=ids.map(t=>({trial:t,base:Q.source(t,'A').pt,book:books[t%9]}));
fs.writeFileSync(process.argv[3],JSON.stringify(out),{flag:'wx'});
