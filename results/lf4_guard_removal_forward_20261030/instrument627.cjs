'use strict';
const fs=require('fs'),gen=require('./generate627.cjs'),m=require('./physical627.cjs');
let p=gen.packet(627900000,'instrument'),k=p[0].key,found=null,checked=0;
for(let body=0;body<9;body++){
 let a=m.run(k,p[0].pt[body],false),b=m.run(k,p[0].pt[body],true);
 for(let i=0;i<a.trace.length;i++){
  const x=a.trace[i],y=b.trace[i];
  if(!found){
   if(JSON.stringify(x.deck)!==JSON.stringify(y.deck)||JSON.stringify(x.history)!==JSON.stringify(y.history))throw Error('persistent states disagree');
   if(y.selected){if(x.face===y.face)throw Error('selected guard had no effect');found={body,tick:i,plain:p[0].pt[body][i],ng:x,guard:y};}
   else if(x.face!==y.face)throw Error('unselected guard changed output');
   checked++;
  }
 }
}
if(!found)throw Error('no selected guard');
fs.writeFileSync(process.argv[2],JSON.stringify({checked,found,packets:p})+'\n',{flag:'wx'});
