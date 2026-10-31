'use strict';
const fs=require('fs'),readline=require('readline');
const F=require('../flat_arm_redteam_20261030/factory751.cjs'),S=require('../sticky_class_dose_20261030/source748.cjs');
function main(){let [mode,src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'w');for(const q of jobs){let z;
 if(mode==='replay')z={trial:q.trial,source:S.make('BASELINE',q.trial),keys:Object.fromEntries(q.arms.map(a=>[a,a==='K0_LOW'?F.low(q.A,q.language,q.trial):F.build(a,q.A,q.trial)]))};
 else if(mode==='sources')z={trial:q.trial,source:S.make('BASELINE',q.trial)};
 else if(mode==='keys')z={...q,key:F.build(q.arm||'K0',q.A,q.trial)};
 else throw Error(mode);fs.writeSync(fd,JSON.stringify(z)+'\n');}fs.closeSync(fd);}
module.exports={F,S};if(require.main===module)main();
