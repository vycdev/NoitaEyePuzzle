// Second cohort under the separately frozen rank-calibration sensitivity.
'use strict';
const fs=require('fs'),path=require('path'),F=require('./family_discrimination_20261027.cjs'),R=require('./related_text_models_20261025.cjs'),N=require('./near_class_hybrid_20261025.cjs'),Net=require('./near_class_hybrid_network_20261025.cjs');
const GEN=path.join(R.ROOT,'results/family_discrimination_20261027/generated'),SEED=202610271928;
function run(f){const fi=F.FAMS.indexOf(f);R.assert(fi>=0);let count=1024,b=Buffer.alloc(count*596*8),m=Buffer.alloc(count*510),cts=[],oracles=[],start=Date.now();for(let t=0;t<count;t++){
 const j=200000+t,{c,p}=F.source(j),k=F.key(f,c.alphabet.length,R.A.rng(SEED+200000000+fi*900001+j*109),c),ct=p.plaintext.map(x=>F.encode(k,x));
 R.eq(ct.flatMap((x,i)=>ct.slice(i+1).map(y=>R.lcp(x,y))),R.PREFIX);R.assert(ct.every(x=>x.every((v,j)=>!j||v!==x[j-1])));
 const e=N.extras(ct),v=[...e.values,...Net.measure(ct,e.hits).values];v.forEach((x,j)=>b.writeDoubleLE(x,(t*596+j)*8));e.masks.forEach((x,j)=>m[t*510+j]=x);cts.push(ct);
 if(t<2){ct.forEach((x,i)=>R.eq(F.decode(k,x),p.plaintext[i]));oracles.push({family:f,trial:t,language:t%2?'fi':'en',key:k,plaintext:p.plaintext,ciphertext:ct,values:v,masks:e.masks});}
 if(t%128===0)console.log(JSON.stringify({family:f,t,elapsed_s:(Date.now()-start)/1000}));
 }
 for(let [s,v] of [['.f64',b],['.u8',m],['_packets.json',JSON.stringify(cts)],['_oracles.json',JSON.stringify(oracles)]])fs.writeFileSync(path.join(GEN,'rank_'+f+s),v,{flag:'wx'});
 console.log(JSON.stringify({family:f,status:'COMPLETE',count,elapsed_s:(Date.now()-start)/1000}));}
if(require.main===module)run(process.argv[2]);
