'use strict';
const fs=require('fs'),W=require('./worker.cjs'),SOURCE=require('./source.cjs'),R=require('../../scripts/related_text_models_20261025.cjs');
const arms=['NAT','M0','M1','M3','LATE','REFRAIN','AIM','PLANT'],cases=[];
for(const trial of [398099001,398099005]){
 const A=trial%9<3?27:30,pt=R.LENGTHS.map(n=>Array.from({length:n},(_,j)=>j%A));
 for(const f of SOURCE.forks())for(let j=0;j<f.children.length;j++)for(const i of f.children[j])pt[i][f.fork]=(j+f.fork)%A;
 R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 const base={pt,alphabet:'A'.repeat(A),baseline_events:[]};
 for(const arm of arms){const z=W.surrogate(base,arm,trial);cases.push({trial,arm,attempts:z.attempts,gap:z.gap,Q:W.qprofile(z.pt).starts});}
}
fs.writeFileSync(process.argv[2],JSON.stringify({status:'PASS',artificial_sources:true,cases},null,2)+'\n');
