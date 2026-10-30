'use strict';
const fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'../..');
const W=require('./worker489.cjs'),T=require('./source.cjs'),K=require('./k0.cjs'),Core=require('./core.cjs'),D=require('./detector.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20];
function packet(job){
 const t=job.trial,b=T.packet({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386,stage:'489'});
 const k=K.key('K0',Core.key('RA12',b.key,t),t),e=W.erase(b.pt,k.read.length,t),z=W.plant(e.pt,job.level,t),p=z.pt,S=p.map(s=>K.codec(k,s).out),H=D.detect(S).H;
 const chars=W.physical(k,p,S),tree=p.flatMap((s,i)=>p.slice(i+1).map(v=>R.lcp(s,v)));
 if(JSON.stringify(tree)!==JSON.stringify(R.PREFIX))throw Error('tree');
 return {...job,book:b.book,language:b.language,key:k,source:b.pt,erased:e.pt,edits:e.edits,pt:p,events:z.events,S,H,chars};
}
module.exports={packet};
if(require.main===module){
const [jobs,out,deadline]=process.argv.slice(2),j=JSON.parse(fs.readFileSync(jobs)),fd=fs.openSync(out,'wx');
for(let i=0;i<j.length;i++){if(Date.now()/1000>+deadline)throw Error('deadline');fs.writeSync(fd,JSON.stringify(packet(j[i]))+'\n');if((i+1)%128===0)console.error(i+1);}
fs.closeSync(fd);

}
