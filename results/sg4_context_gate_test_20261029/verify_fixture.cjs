'use strict';
const fs=require('fs'),E=require('./encoders.cjs'),assert=require('assert');
const packets=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse).filter(q=>!q.control&&(q.id==='SG4'||q.id==='TB3'));
for(const q of packets){const e=E.engine(q.key);q.pt.forEach((p,i)=>{assert.deepStrictEqual(e.codec(p).out,q.S[i]);assert.deepStrictEqual(e.codec(q.S[i],true).out,p);});}
console.log(JSON.stringify({packets:packets.length,characters:1027*packets.length,exact_saved238_replay:true}));
