'use strict';
// Only the explicitly permitted unchanged vendor-key and encoder path is used.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),P=__dirname;
require(ROOT+'/results/record_window_20261102/keys894.cjs');
const M=require(ROOT+'/results/eye_map_source_20261030/machine740.cjs');
let counts={I_ARC:0,K_N1:0},chars={I_ARC:0,K_N1:0},doubles={I_ARC:0,K_N1:0};
let seqHashes=[],keyHashes={I_ARC:[],K_N1:[]};
for(const line of fs.readFileSync(process.argv[2],'utf8').trim().split('\n')){
 const q=JSON.parse(line),tag='899|key-roundtrip|'+q.index,buf=crypto.createHash('sha256').update(tag).digest();
 let s=buf.readUInt32LE(0);const seq=Array.from({length:1027},()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return Math.floor(s/4294967296*q.A);});
 seqHashes.push(crypto.createHash('sha256').update(JSON.stringify(seq)).digest('hex'));
 for(const [name,k] of [['I_ARC',q.ir],['K_N1',q.old111]]){
  if(!k||k.not_built)throw Error('not built '+name);
  const enc=M.codec(k,seq).out,dec=M.codec(k,enc,true).out;
  if(JSON.stringify(seq)!==JSON.stringify(dec))throw Error('roundtrip '+name);
  for(let i=1;i<enc.length;i++)doubles[name]+=enc[i]===enc[i-1];
  keyHashes[name].push(crypto.createHash('sha256').update(JSON.stringify(k)).digest('hex'));
  counts[name]++;chars[name]+=seq.length;
 }
}
if(Object.values(counts).some(n=>n!==64)||Object.values(doubles).some(n=>n!==0))throw Error('control count/doubles');
const result={status:'PASS_VENDOR_KEY_ROUNDTRIPS_ONLY',counts,chars,doubles,distinctKeys:Object.fromEntries(Object.entries(keyHashes).map(([k,v])=>[k,new Set(v).size])),sequence_namespace:'899|key-roundtrip|index',sequenceHashes:seqHashes,keyHashes,encoder:'unchanged machine740.codec',I_ARC_key:'keys894 ir',K_N1_key:'keys894 check.old111 = keys870.build(ir,trial,K0P,IRREG,3)',no_source_factory_called:true,full_stage2_credit:false};
fs.writeFileSync(P+'/KEY_ROUNDTRIPS.json',JSON.stringify(result,null,2)+'\n');
process.stdout.write(JSON.stringify({counts,chars,doubles,distinctKeys:result.distinctKeys})+'\n');
