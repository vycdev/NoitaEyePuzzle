'use strict';
// Only byte-pinned source748 and permitted machine740 constructors are reused.
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const P=__dirname,Old=path.resolve(P,'../sticky_class_dose_20261030');
const Source=require(Old+'/source748.cjs'),Base=require(Old+'/machine740.cjs');
const V=Old+'/generated/closure/vendor/results/marathon31_delayed_commit_20261030';
const Core=require(V+'/core.cjs'),TC=require(V+'/tc109.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tag){let state=crypto.createHash('sha256').update(JSON.stringify([751000000,...tag])).digest().readUInt32LE(0);return {below(n){state=(state+0x6d2b79f5)|0;let t=Math.imul(state^(state>>>15),state|1);t^=t+Math.imul(t^(t>>>7),t|61);return Math.floor(((t^(t>>>14))>>>0)/4294967296*n);}};}
function shuffle(xs,r){let z=xs.slice();for(let i=z.length-1;i>0;i--){let j=r.below(i+1);[z[i],z[j]]=[z[j],z[i]];}return z;}
function k0(A,trial){const b=TC.makeKey({m:16,level:3,c:.015673386,trial},A),core=Core.key('RA12',b,trial);return {key:Base.key('K0',core,A,trial),core};}
function build(arm,A,trial){
 const z=k0(A,trial);if(arm==='K0'||arm==='K0_LOW')return {...z.key,dose:{numerator:0,denominator:1,realized:0},draws:1};
 if(arm==='R_6_3')return Base.key(arm,z.core,A,trial);
 let k=structuredClone(z.key),r=rng('intervention',arm,trial),F=k.regionF,N=k.regionN,fsites=new Set(F),S=k.S.slice();
 if(arm==='SHUFFLE_LEAK_020'){let f=shuffle(F,r),n=shuffle(N,r);for(let i=0;i<8;i++)[S[f[i]],S[n[i]]]=[S[n[i]],S[f[i]]];}
 if(!['SHUFFLE_LEAK_020','SWAP_CROSS_025'].includes(arm))throw Error('arm');
 k.S=S;k.actions=[];k.tapes=[];k.tape_attempts=[];let crossCount=0;
 for(let a=0;a<A;a++){
  let tries=0;
  for(;;){if(++tries>100000)throw Error('tape rejection cap');let T=ids(83),tape=[],cross=0;
   for(let i=0;i<8;i++){let x=r.below(83),opposite=r.below(1e9)/1e9<(arm==='SWAP_CROSS_025'?.25:.015673386),pool=fsites.has(x)?(opposite?N:F):(opposite?F:N),choices=pool.filter(y=>y!==x),y=choices[r.below(choices.length)];tape.push([x,y]);[T[x],T[y]]=[T[y],T[x]];cross+=opposite;}
   const U=T.map(x=>S[x]);if(k.read.some(p=>U[p]===k.read[a]))continue;
   k.actions.push(U);k.tapes.push(tape);k.tape_attempts.push(tries);crossCount+=cross;break;
  }
 }
 let num=arm==='SHUFFLE_LEAK_020'?F.filter(x=>!fsites.has(S[x])).length:crossCount,den=arm==='SHUFFLE_LEAK_020'?41:8*A;
 k.id=arm;k.kind='K0';k.guard=true;k.d=0;k.dose={numerator:num,denominator:den,realized:num/den};k.factory751=true;return k;
}
// Exact iid expectation, sparse inverse-card transition, powers before averaging.
const freq=JSON.parse(fs.readFileSync(Old+'/FREQUENCIES.json'));
function predict(k,lang,maxgap=12){
 const pi=freq[lang].pi,A=pi.length,U=k.actions,inv=U.map(p=>{let z=ids(83);for(let x=0;x<83;x++)z[p[x]]=x;return z;}),rho=Array(83).fill(0);let v=Array(83).fill(0);
 for(let a=0;a<A;a++){rho[k.read[a]]+=pi[a];v[inv[a][k.read[a]]]+=pi[a];}
 const probs=[];
 for(let g=1;g<=maxgap;g++){
  probs.push(v.reduce((s,x,p)=>s+x*rho[p],0));let w=Array(83).fill(0);
  for(let a=0;a<A;a++)if(pi[a])for(let p=0;p<83;p++)w[inv[a][p]]+=pi[a]*v[p];v=w;
 }
 const lengths=[98,102,117,101,136,123,118,119,113];return {probs,total:probs.slice(1,12).reduce((s,p,j)=>s+p*lengths.reduce((n,l)=>n+l-j-2,0),0)};
}
function low(A,lang,trial){const begin=Date.now();for(let i=0;i<10000;i++){let kt=751000000000+trial*10000+i,k=build('K0_LOW',A,kt),p=predict(k,lang);if(p.total<150)return {...k,id:'K0_LOW',accepted_key_trial:kt,draws:i+1,predicted_total:p.total};}throw Error('LOW acceptance cap');}
function main(){let [mode,src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'w');for(const q of jobs){let record;
 if(mode==='lowkeys'){let k=low(q.A,q.language,q.trial);record={...q,key:k,prediction:predict(k,q.language)};}
 else if(mode==='keys'){let k=build(q.arm,q.A,q.trial);record={...q,key:k,prediction:q.arm==='R_6_3'?null:predict(k,q.language)};}
 else if(mode==='bases'){let s=Source.make('BASELINE',q.trial);record={trial:q.trial,source:s,keys:Object.fromEntries((q.arms||['K0','R_6_3']).map(arm=>[arm,arm==='K0_LOW'?low(s.A,q.language,q.trial):build(arm,s.A,q.trial)]))};}
 else throw Error('mode');fs.writeSync(fd,JSON.stringify(record)+'\n');if(q.progress)process.stderr.write(q.trial+'\n');}fs.closeSync(fd);}
module.exports={build,k0,low,predict,rng,shuffle};if(require.main===module)main();
