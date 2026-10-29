'use strict';
// 304 block null: 2048 feasible transpositions then whole residual shuffles.
const crypto=require('crypto');
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([271000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function draw(S,H,trial,arm){
 const r=rng('block-null',trial,arm),open=[24,24,24,5,9,5,20,20,20];
 const block=S.map(s=>s.map(()=>false)),fixed=S.map((s,i)=>s.map((_,t)=>t<=open[i]));
 for(const h of H)for(let t=0;t<h.length;t++){block[h.i][h.start+t]=true;block[h.j][h.other_start+t]=true;}
 const must=new Set();for(let i=0;i<9;i++)for(let t=0;t<S[i].length;t++)if(block[i][t]&&fixed[i][t])must.add(S[i][t]);
 const hist=S.map(s=>{let z=Array(83).fill(0);for(let a of s)z[a]++;return z});let perm=Array.from({length:83},(_,i)=>i),accepted=0;
 function bases(p){const out=S.map((s,i)=>s.map((v,t)=>fixed[i][t]?v:block[i][t]?p[v]:null));
  for(let i=0;i<9;i++){let n=hist[i].slice();for(const a of out[i])if(a!==null)n[a]--;if(n.some(x=>x<0))return null;
   for(let t=1;t<out[i].length;t++)if(out[i][t]!==null&&out[i][t]===out[i][t-1])return null;}return out;}
 for(let t=0;t<2048;t++){let a=r.below(83),b=r.below(83);if(a===b||must.has(a)||must.has(b))continue;let p=perm.slice();[p[a],p[b]]=[p[b],p[a]];if(bases(p)){perm=p;accepted++;}}
 let out=bases(perm),attempts=[],free=0;
 for(let i=0;i<9;i++){
  let n=hist[i].slice(),positions=[];out[i].forEach((v,t)=>v===null?positions.push(t):n[v]--);free+=positions.length;
  let pool=[];n.forEach((count,v)=>{for(let z=0;z<count;z++)pool.push(v)});let good=false;
  for(let k=1;k<=100000;k++){let z=pool.slice();for(let t=z.length-1;t>0;t--){const j=r.below(t+1);[z[t],z[j]]=[z[j],z[t]];}let row=out[i].slice();positions.forEach((t,j)=>row[t]=z[j]);
   if(row.every((v,t)=>!t||v!==row[t-1])){out[i]=row;attempts.push(k);good=true;break;}}
  if(!good)throw Error('residual rejection cap');
 }
 return {S:out,info:{perm,accepted,proposals:2048,free_positions:free,attempts,changed_positions:S.reduce((s,row,i)=>s+row.filter((v,t)=>v!==out[i][t]).length,0)}};
}
const fs=require('fs');const input=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(input.map(x=>draw(x.S,x.H,x.trial,x.arm))));
