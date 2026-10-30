'use strict';
const E=require('./encoders.cjs'), fs=require('fs');
const fd=fs.openSync(__dirname+'/generated/toy381.jsonl','w');
const ids=n=>Array.from({length:n},(_,i)=>i);
let ncase=0;
for(const [N,A] of [[6,2],[7,3],[9,4]])for(let j=0;j<120;j++)for(const id of ['TC5','TC6','TC7']){
 const r=E.rng('toy381',N,A,j,id),deck=E.shuffle(ids(N),r),S=E.shuffle(ids(N),r),read=E.shuffle(ids(N),r).slice(0,A),core_pairs=ids(A).map(()=>ids(8).map(()=>{let x=r.below(N),y=r.below(N-1);return [x,y>=x?y+1:y]}));
 const core={deck,S,read,regionF:ids(N),regionN:ids(N),core_pairs,actions:core_pairs.map(ps=>E.pull(N,ps).map(p=>S[p]))};
 const k=E.key(id,core,j),pt=ids(80).map(()=>r.below(A)),z=E.codec(k,pt),d=E.codec(k,z.out,true);
 if(JSON.stringify(d.out)!==JSON.stringify(pt)||E.codec(k,d.out).out.some((v,i)=>v!==z.out[i])||z.out.some((v,i)=>i&&v===z.out[i-1]))throw Error('roundtrip');
 for(let a=0;a<A;a++){let t=ids(N);for(const [x,y] of core_pairs[a].slice(0,+id.slice(2)))[t[x],t[y]]=[t[y],t[x]];if(k.actions[a].some((v,i)=>v!==S[t[i]]))throw Error('action');}fs.writeSync(fd,JSON.stringify({id,trial:j,key:k,pt:[pt],S:[z.out],trace:[{guards:z.guards}]})+'\n');ncase++;
}
fs.closeSync(fd);console.log(JSON.stringify({cases:ncase,per_arm:360,cells:[[6,2],[7,3],[9,4]],status:'PASS'}));
