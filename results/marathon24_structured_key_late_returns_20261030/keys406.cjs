'use strict';
// Only this sampler varies. All keys are consumed with canonical id=K0,H=0.
const crypto=require('crypto'),ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([406000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(xs,r){let a=xs.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function inverse(p){let q=[];p.forEach((x,i)=>q[x]=i);return q;}
function tape(p){let v=ids(p.length),ps=[];for(let i=0;i<p.length;i++)if(v[i]!==p[i]){let j=v.indexOf(p[i]);[v[i],v[j]]=[v[j],v[i]];ps.push([i,j]);}
 if(ps.length>8||ps.length%2)throw Error('not an eight-swap permutation');while(ps.length<8)ps.push([0,1],[0,1]);return ps;}
function rotation(p,sites,e){let m=sites.length;e=(e%m+m)%m;sites.forEach((x,i)=>p[x]=sites[(i+e)%m]);}
function make(id,A,trial){
 const r=rng('key',id,trial),alpha=1+r.below(82),beta=r.below(83),deck=ids(83).map(x=>(alpha*x+beta)%83),read=ids(A).map(a=>2*a),S=ids(83).map(x=>(x+1)%83);
 let w=r.below(['PC9','IR9','ER82','NT9'].includes(id)?33:37),params={alpha,beta,w},T=[],exponents=[];
 const polynomial=['PC9','IR9','ER82'].includes(id);let coeff;
 if(polynomial){coeff=[r.below(9),r.below(9),[1,2,4,5,7,8][r.below(6)]];params.coeff=coeff;}
 if(id==='IR9'||id==='ID83'){let u=1+r.below(40),v=r.below(41);params.reader=[u,v];for(let a=0;a<A;a++)read[a]=2*((u*a+v)%41);}
 if(id==='ER82')for(let x=0;x<83;x++)S[x]=x===82?82:(x+1)%82;
 let mask;if(id==='WT10'){mask=1+r.below(31);params.mask=mask;w=0;params.w=0;}
 for(let a=0;a<A;a++){
  let p=ids(83),e=0,at=2*w;
  if(['AP10','OR10'].includes(id))e=a<3?a:r.below(3);
  if(id==='SA10'){at=2*((w+5*a)%37);e=a===0?0:a===1?1:a===2?2:1+r.below(2);}
  if(polynomial){e=(coeff[0]+coeff[1]*a+coeff[2]*a*a)%9;rotation(p,ids(9).map(j=>2*w+2*j),e);}
  else if(['AP10','SA10'].includes(id))rotation(p,ids(10).map(j=>at+j),2*e);
  else if(id==='OR10'){rotation(p,ids(5).map(j=>at+2*j),e);rotation(p,ids(5).map(j=>at+2*j+1),-e);}
  else if(id==='DB8'){e=a<2?a:r.below(2);if(e)for(let j=0;j<8;j++)[p[4*j],p[4*j+2]]=[p[4*j+2],p[4*j]];}
  else if(id==='RF10'){e=a<2?a:r.below(2);for(let j=0;j<10;j++)p[at+j]=at+((2*e-j+10)%10);}
  else if(id==='CG10'){if(!params.code)params.code=[1+r.below(A-1),r.below(A)];e=((params.code[0]*a+params.code[1])%A)%3;rotation(p,ids(10).map(j=>at+j),2*e);}
  else if(id==='WT10'){let x=a&mask;while(x){e^=x&1;x>>=1;}rotation(p,ids(10),2*e);}
  else if(id==='NT9'){e=a<3?a:r.below(3);for(let j=0;j<3;j++)rotation(p,ids(3).map(k=>2*w+2*(j*3+k)),e);}
  else if(id!=='ID83')throw Error('family '+id);
  exponents.push(e);T.push(p);
 }
 const tapes=T.map(tape),actions=T.map(p=>p.map(x=>S[x]));
 for(let a=0;a<A;a++)if(read.some(x=>actions[a][x]===read[a]))throw Error('illegal no-double key '+id);
 return {id:'K0',family:id,H:0,trial,deck,read,S,actions,tapes,params,exponents,guard_universally_inactive:true};
}
module.exports={rng,shuffle,ids,inverse,tape,rotation,make};
