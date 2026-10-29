'use strict';
const fs=require('fs'),path=require('path'),orig=fs.readFileSync,seen=new Set();
const allowed=process.env.NOITA_ALLOWED249?new Set(JSON.parse(orig.call(fs,process.env.NOITA_ALLOWED249,'utf8')).paths):null,gen=path.resolve(__dirname,'generated')+path.sep;
fs.readFileSync=function(p,...a){if(typeof p==='string'){let s=path.resolve(p);if(s.includes('/scratch/')||s.includes('messages.json')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json'))throw Error('forbidden input '+s);if(allowed&&!s.startsWith(gen)&&!allowed.has(s))throw Error('undeclared input '+s);seen.add(s);}return orig.call(this,p,...a);};
const T=require('../marathon17_20261029/source121.cjs');
const [src,dst]=process.argv.slice(2),trials=JSON.parse(fs.readFileSync(src));const fd=fs.openSync(dst,'wx');
for(const t of trials){const p=T.packet({id:'TB3',trial:t,m:16,level:3,c:.015673386,stage:'step249'});fs.writeSync(fd,JSON.stringify(p)+'\n');}
fs.closeSync(fd);fs.writeFileSync(dst+'.io.json',JSON.stringify({reads:[...seen].sort(),modules:Object.keys(require.cache).sort()},null,2)+'\n',{flag:'wx'});
