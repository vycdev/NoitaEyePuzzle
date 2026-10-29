'use strict';
// Diagnostic: independently replay all authenticated selected synthetic packets.
const fs=require('fs'),crypto=require('crypto'),path=require('path'),C=require('./census.cjs'),physical=require('./physical.cjs');
const H=__dirname,sha=x=>crypto.createHash('sha256').update(typeof x==='string'?x:JSON.stringify(x)).digest('hex'),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),assert=(x,s)=>{if(!x)throw Error(s)};
for(const i of JSON.parse(fs.readFileSync(path.join(H,'INPUTS.json')))){const b=fs.readFileSync(i.path);assert(b.length===i.bytes&&crypto.createHash('sha256').update(b).digest('hex')===i.sha256,'input hash');}
const packets=C.get(),counts={},receipts=[];let characters=0;
for(const p of packets){let k=C.key(p),pt=p.S.map(s=>physical(k,s,true));assert(sha(pt)===(p.source_sha||p.source_hash),'source digest '+p.trial);assert(eq(pt.map(s=>physical(k,s,false)),p.S),'encode '+p.trial);let n=pt.reduce((a,b)=>a+b.length,0);characters+=n;let group=p.id+'/'+p.language+'/'+p._stage;counts[group]=(counts[group]||0)+1;receipts.push({id:p.id,language:p.language,trial:p.trial,stage:p._stage,characters:n,key_hash:p.key_hash,source_hash:p.source_sha||p.source_hash});}
const result={status:'PHYSICAL_REPLAY_PASSED_NO_FORMAL_CENSUS_PASS',packets:packets.length,characters,counts,receipts};fs.writeFileSync(path.join(H,'ALL_PACKET_PHYSICAL.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({status:result.status,packets:result.packets,characters,counts}));
