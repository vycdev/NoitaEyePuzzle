'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const out=path.resolve(__dirname),root=path.resolve(out,'../..'),reads=new Set(),orig=fs.readFileSync;
fs.readFileSync=function(p,...rest){if(typeof p==='string'){const x=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_INPUT|EYE_REPEAT_MAP|\/MAPS\.json|\/step123|known_plaintext.*20261029/.test(x))throw Error('Forbidden '+x);reads.add(x);}return orig.call(this,p,...rest);};
const W=require(root+'/results/tc_late_onset_20261029/worker.cjs');
const packets=[];for(let i=0;i<4;i++){let trial=142000000+i;const z=W.packet({id:'TB3',level:3,m:16,c:.015673386,trial,stage:'step142_count_only'});packets.push(z);}
fs.writeFileSync(out+'/generated/full_count_packets.json',JSON.stringify(packets));
fs.writeFileSync(out+'/COUNT_INPUT_PINS.json',JSON.stringify([...reads].sort().map(p=>{const b=orig.call(fs,p);return {path:p,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};}),null,2)+'\n');
console.log(JSON.stringify({packets:packets.length,characters:packets.reduce((s,p)=>s+p.pt.flat().length,0),reads:reads.size}));
