// Benign portable implementation: reads only an explicit synthetic input packet.
'use strict';
const fs=require('fs');
const mod=x=>((x%83)+83)%83;
function rng(seed){let s=seed>>>0;return n=>{s^=s<<13;s^=s>>>17;s^=s<<5;return (s>>>0)%n;};}
function recover(p,seconds,seed,unknown){
 const A=p.A,bodies=p.plaintext.map((pt,j)=>({p:pt,c:p.ciphertext[j]})),random=rng(seed),begin=Date.now(),end=begin+seconds*1000;
 let evaluations=0,counts=new Uint16Array(83*83),rp=new Uint16Array(83),cp=new Uint16Array(83),d=new Int16Array(83),edges=[];
 for(let b of bodies){let last=new Int16Array(83).fill(-1),prev=new Int16Array(83);for(let t=0;t<b.p.length;t++){
  let c=b.c[t],a=b.p[t];if(last[c]>=0)edges.push([prev[c],a,mod(t-last[c]-1)]);last[c]=t;prev[c]=a;}}
 const copy=k=>({read:k.read.slice(),dest:k.dest.slice()});
 function score(k,deck=false){evaluations++;counts.fill(0);rp.fill(0);cp.fill(0);let s=0;
  for(let b of bodies){for(let i=0;i<83;i++)d[i]=i;for(let t=0;t<b.p.length;t++){
   let a=b.p[t],c=b.c[t],x=mod(k.read[a]-t),q=d[x],v=++counts[q*83+c];
   if(v>rp[q]){s+=v-rp[q];rp[q]=v;}if(v>cp[c]){s+=v-cp[c];cp[c]=v;}
   let z=mod(k.dest[a]-t-1);[d[x],d[z]]=[d[z],d[x]];
  }}
  if(deck){let phi=new Array(83).fill(-1),used=new Set();for(let q=0;q<83;q++)for(let c=0;c<83;c++)if(counts[q*83+c]){
   if(phi[c]>=0||used.has(q))throw Error('deck conflict');phi[c]=q;used.add(q);}
   for(let c=0;c<83;c++)if(phi[c]<0)for(let q=0;q<83;q++)if(!used.has(q)){phi[c]=q;used.add(q);break;}
   return phi;
  }return s;
 }
 const legalz=(k,a,z)=>z!==mod(k.read[a]+1)&&!k.read.includes(z);
 const legalbank=(k,a,r)=>k.read.every((v,b)=>a===b||(v!==r&&v!==mod(r-1)&&v!==mod(r+1)));
 const legalr=(k,a,r)=>legalbank(k,a,r)&&!k.dest.includes(r)&&k.dest[a]!==mod(r+1);
 function votes(k){let v=Array.from({length:A},()=>new Uint16Array(83));for(let [a,b,g]of edges){let z=mod(k.read[b]-g);if(legalz(k,a,z))v[a][z]++;}return v;}
 function initdest(k){let v=votes(k);for(let a=0;a<A;a++){let best=-1;for(let z=0;z<83;z++)if(legalz(k,a,z)&&(best<0||v[a][z]>v[a][best]))best=z;k.dest[a]=best;}return k;}
 let degree=new Array(A).fill(0),readDegree=new Array(A).fill(0);for(let [a,b]of edges){degree[a]++;readDegree[b]++;}
 const refs=Array.from({length:A},(_,i)=>i).sort((a,b)=>degree[b]-degree[a]);
 const readOrder=refs.slice().sort((a,b)=>readDegree[b]-readDegree[a]);
 function coord(trial){let k={read:Array.from({length:A},()=>random(83)),dest:Array.from({length:A},()=>random(83))},ref=refs[trial%12];k.dest[ref]=0;
  for(let b=0;b<A;b++){let h=new Uint16Array(83);for(let [a,bb,g]of edges)if(a===ref&&bb===b)h[g]++;let m=Math.max(...h),ties=[];for(let v=0;v<83;v++)if(h[v]===m)ties.push(v);k.read[b]=ties[random(ties.length)];}
  for(let iter=0;iter<20;iter++){
   let order=refs.slice();for(let j=A-1;j>0;j--){let u=random(j+1);[order[j],order[u]]=[order[u],order[j]];}
   for(let a of order)if(a!==ref){let h=new Uint16Array(83);for(let [aa,b,g]of edges)if(aa===a)h[mod(k.read[b]-g)]++;let m=Math.max(...h),ties=[];for(let v=0;v<83;v++)if(h[v]===m)ties.push(v);k.dest[a]=ties[random(ties.length)];}
   for(let b of order){let h=new Uint16Array(83);for(let [a,bb,g]of edges)if(bb===b)h[mod(k.dest[a]+g)]++;let m=Math.max(...h),ties=[];for(let v=0;v<83;v++)if(h[v]===m)ties.push(v);k.read[b]=ties[random(ties.length)];}
  }return k;
 }
 function legalize(k){let r=new Array(A).fill(-1);for(let a of readOrder){let best=-1,bs=-1e9;
  for(let v=0;v<83;v++){if(r.some(q=>q>=0&&(q===v||q===mod(v-1)||q===mod(v+1))))continue;
   let s=0;for(let [aa,b,g]of edges)if(b===a)s+=mod(v-k.dest[aa])===g;
   s=s*100-Math.min(mod(v-k.read[a]),mod(k.read[a]-v));if(s>bs){bs=s;best=v;}}
  if(best<0)return null;r[a]=best;}k.read=r;return initdest(k);
 }
 let best,bs=-1,initial,coordinates=0;
 if(unknown){let coordEnd=Math.min(end,begin+15000);for(let t=0;t<300&&Date.now()<coordEnd;t++){
  let q=legalize(coord(t));if(!q)continue;coordinates++;let s=score(q);if(s>bs){bs=s;best=q;}}
 }else{best=initdest({read:p.read.slice(),dest:new Array(A).fill(0)});bs=score(best);}
 if(!best)throw Error('no legal initialization');initial=bs;
 const target=bodies.reduce((s,b)=>s+2*b.p.length,0);let restarts=0;
 while(bs<target&&Date.now()<end){let k=copy(best),s=bs;
  if(restarts++){
   if(unknown)for(let i=0,n=1+random(4);i<n;i++){let a=random(A),r=random(83);if(!legalbank(k,a,r))continue;k.read[a]=r;let v=votes(k);
    for(let b=0;b<A;b++)if(!legalz(k,b,k.dest[b])){let win=-1;for(let z=0;z<83;z++)if(legalz(k,b,z)&&(win<0||v[b][z]>v[b][win]))win=z;k.dest[b]=win;}}
   for(let i=0,n=1+random(Math.max(1,Math.floor(A/3)));i<n;i++){let a=random(A),z=random(83);if(legalz(k,a,z))k.dest[a]=z;}s=score(k);
  }
  let improved=true;
  while(improved&&s<target&&Date.now()<end){improved=false;let order=refs.slice();for(let j=A-1;j>0;j--){let u=random(j+1);[order[j],order[u]]=[order[u],order[j]];}
   for(let a of order){let old=k.dest[a],winner=old,ms=s;for(let z=0;z<83;z++)if(z!==old&&legalz(k,a,z)){k.dest[a]=z;let v=score(k);if(v>ms){winner=z;ms=v;}}k.dest[a]=winner;if(ms>s){s=ms;improved=true;}if(s===target||Date.now()>=end)break;}
   if(unknown&&s<target)for(let a of order){let old=k.read[a],winner=old,ms=s;for(let r=0;r<83;r++)if(r!==old&&legalr(k,a,r)){k.read[a]=r;let v=score(k);if(v>ms){winner=r;ms=v;}}k.read[a]=winner;if(ms>s){s=ms;improved=true;}}
   if(unknown&&s<target)for(let a of order)for(let b=0;b<a;b++){[k.read[a],k.read[b]]=[k.read[b],k.read[a]];if(legalz(k,a,k.dest[a])&&legalz(k,b,k.dest[b])){let v=score(k);if(v>s){s=v;improved=true;continue;}}[k.read[a],k.read[b]]=[k.read[b],k.read[a]];}
  }
  if(s>bs){bs=s;best=copy(k);}
 }
 return {status:bs===target?'SAT':'UNKNOWN',initial_score:initial,score:bs,target,seconds:(Date.now()-begin)/1000,evaluations,coordinates,restarts,...best,phi:bs===target?score(best,true):[]};
}
module.exports={recover};
if(require.main===module){const p=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));let result=recover(p,+process.argv[4],+process.argv[5],process.argv[6]==='unknown');fs.writeFileSync(process.argv[3],JSON.stringify(result)+'\n',{flag:'wx'});}
