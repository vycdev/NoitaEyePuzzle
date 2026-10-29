'use strict';
const fs=require('fs'),path=require('path'),orig=fs.readFileSync,seen=new Set();
const allowed=process.env.NOITA_ALLOWED249?new Set(JSON.parse(orig.call(fs,process.env.NOITA_ALLOWED249,'utf8')).paths):null,gen=path.resolve(__dirname,'generated')+path.sep;fs.readFileSync=function(p,...a){if(typeof p==='string'){let s=path.resolve(p);if(s.includes('/scratch/')||s.includes('messages.json')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json'))throw Error('forbidden input '+s);if(allowed&&!s.startsWith(gen)&&!allowed.has(s))throw Error('undeclared input '+s);seen.add(s);}return orig.call(this,p,...a);};
const D=require('../../scripts/marathon8b_detector_20261029.cjs'),B=require('../../scripts/b_decomposition_20261029.cjs');
const [src,dst]=process.argv.slice(2),fd=fs.openSync(dst,'wx');
for(const line of fs.readFileSync(src,'utf8').trim().split('\n')){const q=JSON.parse(line);q.H=D.detect(q.S).canonical;q.values=B.measure(q.S,{open:[24,24,24,5,9,5,20,20,20]},['C6']);fs.writeSync(fd,JSON.stringify(q)+'\n');}
fs.closeSync(fd);fs.writeFileSync(dst+'.io.json',JSON.stringify({reads:[...seen].sort(),modules:Object.keys(require.cache).sort()},null,2)+'\n',{flag:'wx'});
