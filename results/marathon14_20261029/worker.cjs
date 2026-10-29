'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json|lag_shape_redteam|step164|run_census/.test(s))throw Error('forbidden '+s);seen.add(s);}return original.call(this,p,...args);};
const QM=require(ROOT+'/results/quarantine_amplitude_dial_20261029/worker.cjs'),T121=require(ROOT+'/results/tc_late_onset_20261029/worker.cjs');
function main(){const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 if(mode==='hand'){require('./packet.cjs');for(const q of require('./hand.cjs').fixtures())fs.writeSync(fd,JSON.stringify(q)+'\n');fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');return;}
 for(let i=0;i<jobs.length;i++){if(Date.now()/1000>=+deadline)throw Error('deadline');const q=jobs[i];let z;
 if(mode==='saved')z=q.saved_kind==='156'?QM.packet(q.job):T121.packet(q.job);else z=require('./packet.cjs').packet(q);
 fs.writeSync(fd,JSON.stringify(z)+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');}
 fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
module.exports={seen};if(require.main===module)main();
