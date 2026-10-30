'use strict';
// Copied and pinned 661/632 factory closure. No target loader is called.
const fs=require('fs'),path=require('path');
const jobs=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const dir=path.join(__dirname,'generated/factory661');
process.env.NOITA_DATA_ROOT=dir;process.env.EDIT_NAMESPACE='738000000';
const W=require(dir+'/worker661.cjs');
function one(trial){
  const {base:b,core}=W.base(trial,'step738'),k=W.key('K0',core,b.key.read.length,trial);
  return {tag:trial,book:b.book,language:trial%9<3?'en':'fi',plaintext:b.pt,
    key:{n:83,a:k.read.length,m:k.tapes[0].length,deck:k.deck,S:k.S,
      read:k.read,F:k.regionF,actions:k.actions,pairs:k.tapes}};
}
fs.writeFileSync(process.argv[3],JSON.stringify(jobs.map(one))+'\n');
