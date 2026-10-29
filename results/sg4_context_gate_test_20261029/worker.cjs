'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
const access=JSON.parse(original.call(fs,path.join(__dirname,'ACCESS.json'))),allowed=new Set(access.read_files),gen=path.join(__dirname,'generated')+path.sep;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!allowed.has(s)&&!s.startsWith(gen))throw Error('undeclared input '+s);seen.add(s);}return original.call(this,p,...args);};
const E=require('./encoders.cjs'),T=require('./source121.cjs'),Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),B=require(ROOT+'/scripts/b_decomposition_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),OPEN=[24,24,24,5,9,5,20,20,20];
function build(base,q,mechanical=false){let key=E.key(q.id,base.key,q.trial);if(q.control)throw Error("no controls requested");const eng=E.engine(key),S=base.pt.map(p=>{const s=eng.codec(p).out;R.eq(eng.codec(s,true).out,p);return s;});R.eq(tree(S),R.PREFIX);R.assert(S.every(s=>s.every((x,i)=>!i||x!==s[i-1])),'double');if(mechanical)return {...q,key,pt:base.pt,S,source_hash:sha(base.pt),base_key_hash:sha(base.key),language:base.language,book:base.book};return {...q,key,pt:base.pt,S,H:D.detect(S).canonical,values:{...Q.measure(S),...B.measure(S,{open:OPEN},['C6'])},source_hash:sha(base.pt),base_key_hash:sha(base.key),key_hash:sha(key),language:base.language,book:base.book,effort:eng.effort()};}
function main(){const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let trial=-1,base;
 for(let i=0;i<jobs.length;i++){if(Date.now()/1000>=+deadline)throw Error('deadline');const q=jobs[i];let z;
  if(mode==='fixture')z=build(q.base,q.job);
  else if(mode==='draw'||mode==='mechanical'){if(trial!==q.trial){base=T.basePacket({id:'TB3',trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage},mode==='mechanical');trial=q.trial;}z=build(base,q,mode==='mechanical');}
  else if(mode==='replay121')z=T.packet(q);else throw Error('mode');fs.writeSync(fd,JSON.stringify(z)+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
if(require.main===module)main();module.exports={build};
