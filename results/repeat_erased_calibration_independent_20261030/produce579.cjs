'use strict';
const fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'generated/mirror'),base=root+'/results/repeat_erased_total_coverage_calibration_20261030/';
const W=require(base+'worker579.cjs'),T=require(base+'source.cjs'),K=require(base+'k0.cjs'),C=require(base+'core.cjs'),D=require('./detector579.cjs');
const R=require(root+'/scripts/related_text_models_20261025.cjs');
function packet(job){let t=job.trial,b=T.packet({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386,stage:'489'}),k=K.key('K0',C.key('RA12',b.key,t),t),e=W.erase(b.pt,k.read.length,t),z=W.plant(e.pt,job.level,t),p=z.pt,S=p.map(s=>K.codec(k,s).out),chars=W.physical(k,p,S);if(JSON.stringify(p.flatMap((s,i)=>p.slice(i+1).map(v=>R.lcp(s,v))))!==JSON.stringify(R.PREFIX))throw Error('tree');return {...job,book:b.book,language:b.language,key:k,erased:e.pt,pt:p,events:z.events,S,H:D.detect(S).H,chars};}
if(require.main===module){let [jobs,out,deadline]=process.argv.slice(2),J=JSON.parse(fs.readFileSync(jobs)),fd=fs.openSync(out,'wx');for(let i=0;i<J.length;i++){if(Date.now()/1000>+deadline)throw Error('deadline');fs.writeSync(fd,JSON.stringify(packet(J[i]))+'\n');if((i+1)%128===0)console.error(i+1)}fs.closeSync(fd)}
module.exports={packet};
