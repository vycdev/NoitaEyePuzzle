'use strict';
const fs=require('fs'),crypto=require('crypto'),E=require('./encoders.cjs'),T=require('./source.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const [input,output,deadline,mode]=process.argv.slice(2),items=JSON.parse(fs.readFileSync(input)),fd=fs.openSync(output,'wx');
for(const item of items){
 if(Date.now()/1000>+deadline)throw Error('awake deadline');
 const trial=mode==='fixture'?item.trial:item;
 const q={id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'287'};
 const base=mode==='fixture'?item:T.packet(q);
 for(const id of ['TB3','FA16','RA12']){
  const key=E.key(id,base.key,trial),engine=E.engine(key),S=[],trace=[];
  for(const p of base.pt){const z=engine.codec(p);if(JSON.stringify(engine.codec(z.out,true).out)!==JSON.stringify(p))throw Error('roundtrip');S.push(z.out);trace.push({guards:z.guards});}
  fs.writeSync(fd,JSON.stringify({id,trial,language:base.language,book:base.book,pt:base.pt,S,key,trace,source_hash:sha(base.pt),base_key_hash:sha(base.key)})+'\n');
 }
}
fs.closeSync(fd);
