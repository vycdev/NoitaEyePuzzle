// Ordinary substitution naming, only after exact physical coverage.
'use strict';
const fs=require('fs'),path=require('path');
function table(c,out){const A=c.alphabet.length,N=A**4,v=new Float32Array(N),freq=new Uint32Array(A);let nums=[...c.text].map(x=>c.alphabet.indexOf(x));
 for(let a of nums)if(a>=0)freq[a]++;
 for(let i=0;i+3<nums.length;i++){let a=nums[i],b=nums[i+1],d=nums[i+2],e=nums[i+3];if(a>=0&&b>=0&&d>=0&&e>=0)v[((a*A+b)*A+d)*A+e]++;}
 for(let i=0;i<N;i++)v[i]=Math.log(v[i]+.05);
 fs.writeFileSync(out,Buffer.from(v.buffer),{flag:'wx'});return {A,alphabet:c.alphabet,freq:[...freq]};
}
function name(p,meta,tablePath,seconds,seed){
 const A=meta.A,b=fs.readFileSync(tablePath),lm=new Float32Array(b.buffer,b.byteOffset,b.byteLength/4),begin=Date.now();let state=seed>>>0;
 const rand=n=>{state^=state<<13;state^=state>>>17;state^=state<<5;return(state>>>0)%n;};
 const sites=[...new Set(p.read)].sort((a,b)=>a-b),index=new Map(sites.map((r,a)=>[r,a]));if(sites.length!==A)throw Error('bank size');
 const rows=p.tokens.map(row=>row.map(r=>{if(!index.has(r))throw Error('incomplete token');return index.get(r);})),freq=new Array(A).fill(0),grams=[];
 for(let row of rows){for(let a of row)freq[a]++;for(let i=0;i+3<row.length;i++)grams.push(row.slice(i,i+4));}
 let affected=Array.from({length:A},()=>[]);grams.forEach((g,i)=>{for(let a of new Set(g))affected[a].push(i);});
 let order=Array.from({length:A},(_,i)=>i).sort((a,b)=>freq[b]-freq[a]),letters=order.slice().sort((a,b)=>meta.freq[b]-meta.freq[a]);
 let initial=new Array(A);order.forEach((a,i)=>initial[a]=letters[i]);
 const value=(g,map)=>lm[((map[g[0]]*A+map[g[1]])*A+map[g[2]])*A+map[g[3]]];
 let best=initial.slice(),bestScore=grams.reduce((s,g)=>s+value(g,best),0),iterations=0,restarts=0;
 while(Date.now()-begin<seconds*1000){let map=initial.slice();if(restarts++)for(let j=0;j<2+rand(A);j++){let a=rand(A),b=rand(A);[map[a],map[b]]=[map[b],map[a]];}
  let cache=grams.map(g=>value(g,map)),s=cache.reduce((a,b)=>a+b,0);
  for(let it=0;it<30000&&Date.now()-begin<seconds*1000;it++){
   let a=rand(A),b=rand(A);if(a===b)continue;let touched=new Set([...affected[a],...affected[b]]),delta=0;[map[a],map[b]]=[map[b],map[a]];
   for(let i of touched)delta+=value(grams[i],map)-cache[i];
   let T=5*Math.pow(.01,it/30000);
   if(delta>=0||rand(1000000000)/1e9<Math.exp(delta/T)){s+=delta;for(let i of touched)cache[i]=value(grams[i],map);if(s>bestScore){bestScore=s;best=map.slice();}}
   else [map[a],map[b]]=[map[b],map[a]];iterations++;
  }
 }
 return {map:best,sites,plaintext:rows.map(row=>row.map(a=>best[a])),score:bestScore,seconds:(Date.now()-begin)/1000,iterations,restarts};
}
module.exports={table,name};
if(require.main===module){
 if(process.argv[2]==='table'){let c=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));let meta=table(c,process.argv[4]);fs.writeFileSync(process.argv[5],JSON.stringify(meta)+'\n',{flag:'wx'});}
 else {let p=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),meta=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));let out=name(p,meta,process.argv[4],+process.argv[6],+process.argv[7]);fs.writeFileSync(process.argv[5],JSON.stringify(out)+'\n',{flag:'wx'});}
}
