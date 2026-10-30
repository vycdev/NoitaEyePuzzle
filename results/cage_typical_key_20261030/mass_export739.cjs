'use strict';
// Delivery adapter only: original frozen key/codec/RNG methods, no model changes.
const fs=require('fs'),M=require('./machines739.cjs'),W=require('./reference739.cjs'),TC=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/tc109.cjs'),Core=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/core.cjs');
const L=[98,102,117,101,136,123,118,119,113],data=[...JSON.parse(fs.readFileSync(__dirname+'/MASS_CONTROLS.json')),...JSON.parse(fs.readFileSync(__dirname+'/MASS_ARMS.json'))],fd=fs.openSync(process.argv[2],'wx');let done=0;
for(let group of data)for(let expected of group.keys){let {A,trial:t}=expected,id=group.id,r=M.rng('iid',t,A),k,prep;if(id.includes('_c')){k=M.key(id,A,t);prep=M.prepare(k);}else{let b=TC.makeKey({trial:t,m:16,level:3,c:.015673386},A),core=Core.key('RA12',b,t);k=W.key(id,core,A,t);}
 let pt=[],S=[],guards=0,selected_guards=0,replicas=[];
 for(let j=0;j<16;j++){let words=L.map(n=>Array.from({length:n},()=>r.below(A))),enc=words.map(s=>id.includes('_c')?M.codec(k,s,false,null,prep):W.M.codec(k,s)),ss=enc.map(x=>x.out),g=M.gaps(ss);replicas.push([g.O,g.V]);pt.push(...words);S.push(...ss);guards+=enc.reduce((n,z)=>n+z.guards,0);selected_guards+=enc.reduce((n,z)=>n+z.selected_guards,0);}
 if(JSON.stringify(replicas)!==JSON.stringify(expected.replicas))throw Error('mass replay');fs.writeSync(fd,JSON.stringify({id,trial:t,key:k,pt,S,guards,selected_guards,expected})+'\n');if(++done%64===0)process.stderr.write(JSON.stringify({keys:done,total:768,utc:new Date().toISOString()})+'\n');}
fs.closeSync(fd);
