process.stderr.write('779_NODE_KEY_ENTRY\n');
process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
'use strict';
const fs=require('fs'),crypto=require('crypto');
const P='/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030';
const pin='78399134ac6accf3c9593f52987a99d4f5c92f8a8051aa4faf6ac290476d7714';
if(crypto.createHash('sha256').update(fs.readFileSync(P+'/machine740.cjs')).digest('hex')!==pin)throw Error('machine pin');
const M=require(P+'/machine740.cjs'),V=P+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030';
const TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs');
const [src,dst,pins]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),out=fs.openSync(dst,'wx');
function beat(){const c=process.cpuUsage();if(process.env.CPU779_PATH)fs.writeFileSync(process.env.CPU779_PATH,String((c.user+c.system)/1e6));}
for(let i=0;i<jobs.length;i++){const q=jobs[i],base=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A),core=Core.key('RA12',base,q.trial);fs.writeSync(out,JSON.stringify({...q,keys:Object.fromEntries(['K0','R_6_3'].map(a=>[a,M.key(a,core,q.A,q.trial)]))})+'\n');if(i%16===0)beat();}
fs.closeSync(out);beat();
fs.writeFileSync(pins,JSON.stringify(Object.keys(require.cache).map(p=>({path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')})),null,2)+'\n');
