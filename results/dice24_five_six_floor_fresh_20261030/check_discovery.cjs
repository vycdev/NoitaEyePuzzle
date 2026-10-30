'use strict';
const fs=require('fs'),vm=require('vm'),D=require('./discover.cjs');
// Scale length/strength constants in pinned detector for exhaustive short-word oracle.
let src=fs.readFileSync(__dirname+'/detector.cjs','utf8').replaceAll('24','3').replace('size-kinds>=3','size-kinds>=1');
let mod={exports:{}};vm.runInNewContext(src,{require,module:mod,exports:mod.exports,process:{argv:[]},console});let count=0;
const words=[];for(let n=0;n<64;n++)words.push(Array.from({length:6},(_,i)=>(n>>i)&1));
for(const a of words)for(const b of words){let x=D.detect([a,b],3,1),y=mod.exports.detect([a,b]);if(JSON.stringify(x)!==JSON.stringify(y))throw Error(JSON.stringify({a,b,x,y}));count++;}
console.log(JSON.stringify({exhaustive_pairs:count,status:'PASS'}));
