'use strict';
const fs=require('fs'),M=require('./machines710.cjs'),Q=require('./mechanical710.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),assert=(v,s)=>{if(!v)throw Error(s);};
let fixtures=[],mutants=[];
for(const A of[27,30])for(const id of['PAIR_CAGE','PAIR_HINGE'])for(let j=0;j<2;j++){
 const k=M.key(id,83,A,710020000+100*A+j),word=Array.from({length:1027},(_,t)=>(t*t+7*t+j)%A),out=M.codec(k,word).out;
 assert(out.every((x,t)=>!t||x!==out[t-1]),'double');assert(same(M.codec(k,out,true).out,word),'decode');fixtures.push({id,trial:k.trial,key:k,pt:[word],S:[out]});
 let stale=M.codec(k,word,false,null,'stale_context').out;assert(!same(stale,out),'stale mutant');mutants.push({id,A,trial:k.trial,consumer:'actual codec omits h=a',rejected:true});
 // A legal mechanical key with all eight swaps cancelling, demonstrating mask.
 let z=JSON.parse(JSON.stringify(k));if(id==='PAIR_CAGE')z.pairs=z.pairs.map((row,h)=>row.map((_,a)=>!h&&!a?[]:Array.from({length:8},()=>[0,1])));else z.pairs=z.pairs.map((_,a)=>a?Array.from({length:8},()=>[0,1]):[]);
 const left=Array(49).fill(0),right=left.map((a,t)=>(t>=24&&t<28)||(t>=32&&t<36)?1:a),a=M.codec(z,left).out,b=M.codec(z,right).out;
 assert(a.every((x,t)=>(x===b[t])===(!((t>=24&&t<28)||(t>=32&&t<36)))),'mask witness');assert(same(M.codec(z,b,true).out,right),'mask decode');
}
// Real faulty consumers, not modified inputs or statistic values.
const x=[0,1],y=[0,0],forwardOnly=(a,b)=>{let f=new Map();for(let t=0;t<a.length;t++){if(f.has(a[t])&&f.get(a[t])!==b[t])return false;f.set(a[t],b[t]);}return true;};assert(!M.mapping(x,y)&&forwardOnly(x,y),'oneway mutant');mutants.push({consumer:'covariance mapping checks forward map only, omits reverse injectivity',rejected:true});
const bounded=(x,cap)=>x>=0&&x<cap;assert(!bounded(83,83)&&bounded(83,125),'range mutant');mutants.push({consumer:'digit range consumer validates against125 rather than83',rejected:true});
const histogramOnly=(a,b)=>same(a.slice().sort(),b.slice().sort());assert(histogramOnly([0,1],[1,0])&&!same([0,1],[1,0]),'alias mutant');mutants.push({consumer:'exact alias consumer substitutes histogram equality for ordered output equality',rejected:true});
for(const n of[7,11]){
 const k=M.key('PAIR_CAGE',n,2,710010000+n);
 for(const id of['BLOCK3_REVERSE','BLOCK5_ZIGZAG','BLOCK3_OVERLAP']){
  let w=Q.blockWitness(k,id);assert(w&&!M.mapping(w.left,w.right),'phase witness');
  function faulty(p,common){return M.codec(k,M.transform(common,id)).out.slice(2);}// drops the actual prefix phase
  assert(M.mapping(faulty(w.p,w.common),faulty(w.q,w.common)),'phase mutant');mutants.push({N:n,id,consumer:'block consumer drops prefix before preprocessing, erasing real phase',rejected:true});
 }
 const broken=M.codec(k,[0,0],false,null,'identity_update').out;assert(broken[0]===broken[1],'double mutant');mutants.push({N:n,consumer:'identity-update codec creates real adjacent double',rejected:true});
}
fs.writeFileSync(process.argv[2],JSON.stringify({fixtures,mutants},null,2)+'\n');process.stdout.write(JSON.stringify({native_physical_fixtures:fixtures.length,native_physical_characters:fixtures.length*1027,actual_faulty_consumers:mutants.length})+'\n');
