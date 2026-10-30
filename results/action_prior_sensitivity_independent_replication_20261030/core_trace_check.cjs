'use strict';const fs=require('fs'),Module=require('module'),I=require('./independent.cjs');let s=fs.readFileSync(__dirname+'/../marathon18_late_resync_20261029/encoders.cjs','utf8');
s=s.replace('k.core_pairs=[];k.core_attempts=[];','k.core_pairs=[];k.core_attempts=[];k.all_trials=[];');
s=s.replace('let U,T,ps,attempt=0;','let U,T,ps,attempt=0, all=[];');
s=s.replace('U=T.map(p=>b.S[p]);','all.push(ps); U=T.map(p=>b.S[p]);');
s=s.replace('k.actions.push(U);k.core_pairs.push(ps);','k.all_trials.push(all); k.actions.push(U);k.core_pairs.push(ps);');let mod=new Module(__filename,module);mod.filename=__filename;mod.paths=module.paths;mod._compile(s,__filename);
for(let A of [27,30])for(let j=0;j<16;j++){let trial=378000000+j,x=I.factory(trial,A),q=mod.exports.key('RA12',{read:x.read,deck:x.deck,regionF:x.f,regionN:x.n,S:x.shuffle},trial);if(JSON.stringify(x.core.trials)!==JSON.stringify(q.all_trials))throw Error('271 rejection stream mismatch '+A+' '+j)}console.log('32 keys: all accepted and rejected 271 core8 recipes exact');
