'use strict';
const fs=require('fs'),F=require('./constructions599.cjs'),M=require('./machines599.cjs'),plan=JSON.parse(fs.readFileSync(__dirname+'/FORECAST_PLAN.json')),out=[];
for(const family of plan.families)for(const d of plan.delays){let lag=Array(64).fill(0),paths=0;
 for(const [lang,A]of plan.language_alphabets.entries()){
  const k=F.make(family,d,A,599010000+lang),r=F.rng('forecast',lang,d,family);
  for(let i=0;i<plan.paths_per_language;i++){
   let state=M.codec(k,Array.from({length:8},()=>r.below(A))).state,a=r.below(A),b=r.below(A-1);if(b>=a)b++;
   let l=M.tick(k,state,a).state,z=M.tick(k,state,b).state;
   for(let j=0;j<64;j++){const c=r.below(A),u=M.tick(k,l,c),v=M.tick(k,z,c);lag[j]+=+(u.value===v.value);l=u.state;z=v.state;}paths++;
  }
 }
 const bins=[[0,4],[4,8],[8,16],[16,32],[32,64]],eye=[4/144,11/144,17/288,34/576,17/1152],occ=bins.map(([a,b])=>lag.slice(a,b).reduce((x,y)=>x+y,0)/(paths*(b-a))),S2=36*lag.slice(0,32).reduce((x,y)=>x+y,0)/paths,shape=occ.reduce((x,v,i)=>x+(v-eye[i])**2/eye[i],0),distance=Math.max(45-S2,0,S2-95)/50+Math.max(occ[0]-6/144,0)+Math.max(8/144-occ[1],0)+shape;
 out.push({family,d,paths,lag,occupancy:occ,S2,shape,distance});
}
fs.writeFileSync(__dirname+'/PREDICTIONS.json',JSON.stringify({plan,rows:out},null,2)+'\n');
