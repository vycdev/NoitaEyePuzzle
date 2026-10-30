'use strict';
const fs=require('fs');
const root='/Users/vycdev/code/NoitaEyePuzzle-lane3';
const mode=process.argv[2], input=process.argv[3], output=process.argv[4];
if(mode==='source'){
 const T=require(root+'/results/marathon22_s2_late_returns_20261030/source.cjs');
 const B=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs');
 const trials=JSON.parse(fs.readFileSync(input));const fd=fs.openSync(output,'wx');
 for(const trial of trials){
  const base=T.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'main'});
  const core=B.key('RA12',base.key,trial);
  fs.writeSync(fd,JSON.stringify({trial,pt:base.pt,key:base.key,core,book:base.book,language:base.language})+'\n');
 }
 fs.closeSync(fd);
}else if(mode==='null'){
 const D=require(root+'/scripts/marathon8b_detector_20261029.cjs');
 const B=require('./block_null.cjs');const fd=fs.openSync(output,'wx');
 for(const line of fs.readFileSync(input,'utf8').trim().split('\n')){
  const q=JSON.parse(line);q.H=D.detect(q.S).canonical;const n=B.draw(q);
  fs.writeSync(fd,JSON.stringify(q)+'\n');
  fs.writeSync(fd,JSON.stringify({id:q.id+'_NULL',parent_id:q.id,trial:q.trial,control:true,S:n.S,H:D.detect(n.S).canonical,language:q.language,book:q.book,null_receipt:n.null_receipt})+'\n');
 }fs.closeSync(fd);
}else throw Error('bad mode');
