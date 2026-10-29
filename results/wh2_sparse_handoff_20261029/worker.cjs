'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
const pins=JSON.parse(original(ROOT+'/results/marathon14_20261029/MODULE_PINS.json')).pins;
const allowed=new Set(pins.map(x=>x.path));for(const n of ['protocol.json','protocol.sha256','MODULE_PINS.json','GENERATED_MANIFEST.json','generated/pilot_packets.jsonl','generated/pilot_scores.jsonl'])allowed.add(ROOT+'/results/marathon14_20261029/'+n);
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!s.startsWith(__dirname+'/')&&!allowed.has(s))throw Error('outside exact runtime allowlist '+s);if(/\/scratch\/|EYE_PAIR_TABLE|EYE_INPUT|EYE_REPEAT_MAP|\/data\/derived\/messages.json/.test(s))throw Error('forbidden '+s);seen.add(s);}return original.call(this,p,...args);};
const P=require('./packet.cjs');
function main(){const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 const saved=mode==='rehearse'||mode==='saved'?fs.readFileSync(ROOT+'/results/marathon14_20261029/generated/pilot_packets.jsonl','utf8').trim().split('\n').map(JSON.parse):[];
 for(let i=0;i<jobs.length;i++){
  if(Date.now()/1000>=+deadline)throw Error('deadline');const q=jobs[i];let zs;
  if(mode==='saved')zs=[require(ROOT+'/results/marathon14_20261029/packet.cjs').packet(q)];
  else if(mode==='rehearse')zs=P.savedGroup(q,saved.find(s=>s.id==='WH2'&&!s.control&&s.trial===q.trial));
  else if(mode==='hand')zs=require('./hand.cjs').fixtures();
  else zs=P.group(q);
  for(const z of zs)fs.writeSync(fd,JSON.stringify(z)+'\n');
  process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
if(require.main===module)main();
