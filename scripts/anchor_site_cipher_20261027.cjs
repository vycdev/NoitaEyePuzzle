// Language-free, exact physical anchor-site coverage search on synthetic packets.
'use strict';
const fs=require('fs'),mod=x=>((x%83)+83)%83;
function rng(seed){let s=seed>>>0;return n=>{s^=s<<13;s^=s>>>17;s^=s<<5;return (s>>>0)%n;};}
function search(p,seconds,seed,check=false){
 const A=p.A,random=rng(seed),begin=Date.now(),end=begin+1000*seconds,total=p.ciphertext.flat().length;
 const clone=k=>({read:k.read.slice(),dest:k.dest.slice(),phi:k.phi.slice()});
 const inv=new Int16Array(83),deck=new Int16Array(83),bank=new Int16Array(83),dirty=new Uint8Array(83),last=new Int16Array(83),prev=new Int16Array(83);
 let evaluations=0,proposals=0,accepts=0,exchanges=0,best=null,bestScore=-1e100,milestones=[];
 const legalz=(k,a,z)=>!k.read.includes(z)&&z!==mod(k.read[a]+1);
 function legal(k){return new Set(k.phi).size===83&&k.phi.every(x=>x>=0&&x<83)&&k.phi[0]===0&&new Set(k.read).size===A&&k.read.every(r=>!k.read.includes(mod(r+1)))&&k.dest.every((z,a)=>legalz(k,a,z));}
 function evaluate(k,output=false){
  evaluations++;bank.fill(-1);k.read.forEach((r,a)=>bank[r]=a);let covered=0,prefix=0,clean=0,repeat=0,tokens=[],firstMiss=[];
  for(let row of p.ciphertext){for(let c=0;c<83;c++){inv[c]=k.phi[c];deck[k.phi[c]]=c;}last.fill(-1);dirty.fill(0);let good=true,tt=[],first=row.length;
   for(let t=0;t<row.length;t++){
    let c=row[t],x=inv[c],r=mod(x+t),a=bank[r],hit=a>=0;covered+=hit;if(!hit&&good)first=t;good=good&&hit;prefix+=good;
    if(output)tt.push(hit?r:-1);
    if(last[c]>=0&&hit&&prev[c]>=0){repeat++;if(!dirty[c]){let za=k.dest[prev[c]];if(mod(r-za)!==mod(t-last[c]-1))throw Error('clean gap equation');clean++;}}
    last[c]=t;prev[c]=a;dirty[c]=0;
    if(hit){let z=mod(k.dest[a]-t-1),other=deck[z];if(last[other]>=0)dirty[other]=1;[deck[x],deck[z]]=[deck[z],deck[x]];inv[c]=z;inv[other]=x;}
   }
   if(output){tokens.push(tt);firstMiss.push(first);}
  }
  const score=covered+prefix*1e-5+clean*1e-8;
  if(score>bestScore){bestScore=score;best=clone(k);}
  return {score,covered,prefix,clean,repeat,...(output?{tokens,first_misses:firstMiss}:{})};
 }
 function initial(){
  let phi=Array.from({length:83},(_,i)=>i);for(let j=82;j>1;j--){let u=1+random(j);[phi[j],phi[u]]=[phi[u],phi[j]];}
  let read=[];for(let tries=0;read.length<A&&tries<10000;tries++){let r=random(83);if(read.every(v=>v!==r&&v!==mod(r+1)&&v!==mod(r-1)))read.push(r);}
  if(read.length<A)return initial();let k={phi,read,dest:new Array(A).fill(0)};
  for(let a=0;a<A;a++){let z;do{z=random(83);}while(!legalz(k,a,z));k.dest[a]=z;}return k;
 }
 function mutate(k){
  let type=random(100);
  if(type<45){let u=1+random(82),v=1+random(82);if(u===v)return false;[k.phi[u],k.phi[v]]=[k.phi[v],k.phi[u]];return true;}
  if(type<82){let a=random(A),z=random(83);if(!legalz(k,a,z)||z===k.dest[a])return false;k.dest[a]=z;return true;}
  let a=random(A),r=random(83);if(k.read.some((v,b)=>a!==b&&(v===r||v===mod(r+1)||v===mod(r-1))))return false;
  if(k.dest.includes(r)||k.dest[a]===mod(r+1))return false;k.read[a]=r;return true;
 }
 function greedy(k,until){let current=evaluate(k).score;
  for(let a=0;a<A&&Date.now()<until;a++){let old=k.dest[a],win=old,ms=current;
   for(let z=0;z<83;z++)if(z!==old&&legalz(k,a,z)){k.dest[a]=z;let s=evaluate(k).score;if(s>ms){ms=s;win=z;}}
   k.dest[a]=win;current=ms;
  }
  return k;
 }
 if(check){if(!legal(p.key))throw Error('illegal supplied key');let q=evaluate(p.key,true);return {...q,...p.key,coverage:q.covered/total,evaluations,seconds:(Date.now()-begin)/1000};}
 const R=8,states=[],scores=[],temps=Array.from({length:R},(_,i)=>.4*Math.pow(50,i/(R-1)));
 for(let i=0;i<R;i++){let k=initial();greedy(k,Math.min(end,begin+seconds*100));states.push(k);scores.push(evaluate(k).score);}
 let sweep=0,nextLog=begin+30000;
 while(Date.now()<end&&Math.floor(bestScore)<total){
  for(let i=0;i<R;i++)for(let j=0;j<4;j++){
   let q=clone(states[i]);if(!mutate(q))continue;proposals++;let s=evaluate(q).score,delta=s-scores[i];
   if(delta>=0||random(1000000000)/1e9<Math.exp(delta/temps[i])){states[i]=q;scores[i]=s;accepts++;}
  }
  if(++sweep%8===0)for(let i=(sweep/8)%2;i+1<R;i+=2){let delta=(1/temps[i]-1/temps[i+1])*(scores[i+1]-scores[i]);
   if(delta>=0||random(1000000000)/1e9<Math.exp(delta)){[states[i],states[i+1]]=[states[i+1],states[i]];[scores[i],scores[i+1]]=[scores[i+1],scores[i]];exchanges++;}}
  if(sweep%2048===0){states[0]=clone(best);scores[0]=bestScore;states[R-1]=clone(best);for(let j=0;j<A;j++)mutate(states[R-1]);scores[R-1]=evaluate(states[R-1]).score;}
  if(sweep%8192===0&&Date.now()<end){let q=clone(best);greedy(q,Math.min(end,Date.now()+200));}
  if(Date.now()>=nextLog){milestones.push({seconds:(Date.now()-begin)/1000,covered:Math.floor(bestScore),evaluations});nextLog+=30000;}
 }
 if(!legal(best))throw Error('selected key illegal');let q=evaluate(best,true);
 return {...q,...best,status:q.covered===total?'FULL':'INCOMPLETE',coverage:q.covered/total,evaluations,proposals,accepts,exchanges,seconds:(Date.now()-begin)/1000,milestones};
}
module.exports={search};
if(require.main===module){let p=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));let out=search(p,+process.argv[4],+process.argv[5],process.argv[6]==='check');fs.writeFileSync(process.argv[3],JSON.stringify(out)+'\n',{flag:'wx'});}
