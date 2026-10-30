'use strict';
const fs=require('fs'),D=__dirname,M=require('./machines726.cjs'),C=require('./reused705/coded705.cjs'),menu=JSON.parse(fs.readFileSync(D+'/original_MENU.json'));
const rows=[],keys=[],times={};
function census(id,k,trial,seconds){
 if(!k.coverage)k.coverage=M.coverage(k);
 if(!M.noDouble(k)||M.orbit(k.actions,83)!==83){if(menu.arms.includes(id))throw Error('invalid new key');}
 for(const [tape,U] of k.tapes.map((x,j)=>[x,k.actions[j]])){let T=M.ids(83);for(const[x,y]of tape)[T[x],T[y]]=[T[y],T[x]];if(!C.same(U,T.map(x=>k.S[x])))throw Error('tape replay');}
 rows.push({id,trial,seconds,moved_sites:k.actions.map(U=>U.filter((x,j)=>x!==j).length),relative_to_S:k.actions.map(U=>U.filter((x,j)=>x!==k.S[j]).length),coverage:k.coverage,transitive:M.orbit(k.actions,83)===83,cover1:M.cover1(k),construction:k.construction||null});
 keys.push({id,trial,k});
}
const start=performance.now();
for(let j=0;j<256;j++){
 const trial=726001000+j,b=C.B.base(trial,'key_census').base;
 for(const id of menu.arms){const q=menu.spec[id],t=performance.now(),k=M.key(q.shape,q.A,q.m,{...b.key,read:b.key.read.slice(0,5)},trial);census(id,k,trial,(performance.now()-t)/1000);}
 const ck=C.codedKey(5,b,trial);census('P5_BASE',ck,trial,0);
 const core=C.B.base(trial,'key_census').core;census('K0',C.B.key('K0',core,b.key.read.length,trial),trial,0);
 if((j+1)%32===0)process.stderr.write(JSON.stringify({keys_done:(j+1)*6,seconds:(performance.now()-start)/1000})+'\n');
}
for(const id of menu.arms){const r=rows.filter(x=>x.id===id),seconds=r.reduce((s,x)=>s+x.seconds,0),attempts=r.reduce((s,x)=>s+x.construction.attempts,0),valid=r.reduce((s,x)=>s+x.construction.valid,0);times[id]={full_keys:r.length,seconds,keys_per_minute:r.length*60/seconds,attempts,valid,accepted_candidate_rate:valid/attempts,attempts_per_full_key:attempts/r.length,target_pass:r.length*60/seconds>=200&&attempts/r.length<=2000};}
fs.writeFileSync(D+'/KEY_CENSUS.json',JSON.stringify({targets:{max_attempts_per_full_key:2000,min_keys_per_minute:200},factories:times,rows},null,2)+'\n');
fs.writeFileSync(D+'/generated/census_keys.json',JSON.stringify(keys)+'\n');
const kept=menu.arms.filter(a=>times[a].target_pass),dropped=menu.arms.filter(a=>!times[a].target_pass);fs.writeFileSync(D+'/MENU.json',JSON.stringify({...menu,arms:kept,dropped:dropped.map(id=>({id,reason:'FACTORY_LIMITED'}))},null,2)+'\n');
