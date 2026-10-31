process.stderr.write('783_NODE_ENTRY\n');
'use strict';
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const D=__dirname,G=D+'/generated';
function beat(){if(process.env.CPU783_PATH){const c=process.cpuUsage();fs.writeFileSync(process.env.CPU783_PATH,String((c.user+c.system)/1e6));}}
beat();
const original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'&&(/\/scratch\/|\/data\/derived\/messages|EYE_INPUT|\/truth\/|steps?78[24]/.test(path.resolve(p))))throw Error('forbidden read '+p);return original.call(this,p,...args);};
const P='/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030';
const pin='78399134ac6accf3c9593f52987a99d4f5c92f8a8051aa4faf6ac290476d7714';
if(crypto.createHash('sha256').update(fs.readFileSync(P+'/machine740.cjs')).digest('hex')!==pin)throw Error('machine pin');
const M=require(P+'/machine740.cjs'),V=P+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030';
const TC=require(V+'/tc109.cjs'),Core=require(V+'/core.cjs');
const jobs=JSON.parse(fs.readFileSync(G+'/replay_jobs.json')),out=fs.openSync(G+'/replayed_keys.jsonl','w');
for(const q of jobs){const b=TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A),core=Core.key('RA12',b,q.trial);fs.writeSync(out,JSON.stringify({...q,keys:Object.fromEntries(['K0','R_6_3'].map(a=>[a,M.key(a,core,q.A,q.trial)]))})+'\n');beat();}
fs.closeSync(out);
fs.writeFileSync(D+'/CONSTRUCTOR_PINS.json',JSON.stringify(Object.keys(require.cache).map(p=>({path:p,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')})),null,2)+'\n');
beat();
