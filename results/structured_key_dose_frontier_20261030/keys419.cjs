'use strict';
// Only key sampling changes; encoder, source, null, score and replay are frozen.
const K=require('./keys406.cjs'),BASE=require('../marathon18_late_resync_20261029/encoders.cjs'),crypto=require('crypto');
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([419000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
const excluded=new Set();
for(let w=0;w<37;w++)for(let e=0;e<3;e++)for(let family of ['AP','OR']){
 let p=K.ids(83);if(family==='AP')K.rotation(p,K.ids(10).map(j=>2*w+j),2*e);else {K.rotation(p,K.ids(5).map(j=>2*w+2*j),e);K.rotation(p,K.ids(5).map(j=>2*w+2*j+1),-e);}excluded.add(JSON.stringify(p));
}
if(excluded.size!==149)throw Error('aperture union cardinality');
const cache=new Map();
function ring(A,trial){const tag=A+':'+trial;if(cache.has(tag))return cache.get(tag);
 const r=rng('ring',trial,A),alpha=1+r.below(82),beta=r.below(83),S=K.ids(83).map(x=>(x+1)%83),read=K.ids(A).map(a=>2*a),deck=K.ids(83).map(x=>(alpha*x+beta)%83),regionF=K.ids(41).map(x=>2*x),regionN=K.ids(83).filter(x=>!regionF.includes(x));
 const b=BASE.key('RA12',{S,read,deck,regionF,regionN},trial+400000);
 const k={...b,id:'K0',H:0,tapes:b.core_pairs,params:{alpha,beta},family:'R8'};cache.set(tag,k);return k;
}
function structured(family,A,trial){
 const r=rng('structured',family,trial),alpha=1+r.below(82),beta=r.below(83),w=r.below(37),deck=K.ids(83).map(x=>(alpha*x+beta)%83),read=K.ids(A).map(a=>2*a),S=K.ids(83).map(x=>(x+1)%83),T=[],exponents=[];
 for(let a=0;a<A;a++){let p=K.ids(83),e=a<3?a:r.below(3);exponents.push(e);if(family==='AP')K.rotation(p,K.ids(10).map(j=>2*w+j),2*e);else{K.rotation(p,K.ids(5).map(j=>2*w+2*j),e);K.rotation(p,K.ids(5).map(j=>2*w+2*j+1),-e);}T.push(p);}
 return {id:'K0',H:0,deck,read,S,actions:T.map(p=>p.map(x=>S[x])),tapes:T.map(K.tape),params:{alpha,beta,w},exponents,family:family+'10'};
}
function make(id,A,trial){
 // The original names exist solely to deterministically replay406 controls.
 if(['AP10','OR10','SA10'].includes(id))return K.make(id,A,trial);
 if(id==='R8')return ring(A,trial);
 const match=/^(OR|AP)([0-4])$/.exec(id);if(!match)throw Error('dose id '+id);
 const family=match[1],fraction=[0,.125,.25,.5,.75][+match[2]],m=Math.floor(fraction*(A-3)+.5),k=structured(family,A,trial),u=ring(A,trial);
 for(let a=3;a<3+m;a++){
  let b=u,t=b.tapes[a],p=K.ids(83);for(let [x,y] of t)[p[x],p[y]]=[p[y],p[x]];
  let tries=0;while(excluded.has(JSON.stringify(p))){if(++tries>1000)throw Error('nonstructured rejection cap');b=BASE.key('RA12',u,trial+500000+tries);t=b.core_pairs[a];p=K.ids(83);for(let [x,y] of t)[p[x],p[y]]=[p[y],p[x]];}
  k.tapes[a]=t;k.actions[a]=p.map(x=>k.S[x]);
 }
 k.dose={fraction,m,randomized_letters:K.ids(m).map(x=>3+x),excluded_permutations:149};
 for(let a=0;a<A;a++)if(k.read.some(x=>k.actions[a][x]===k.read[a]))throw Error('illegal raw action');
 return k;
}
// Preserve artificial406 RNG in the frozen exporter rehearsal; new sampler uses rng above.
module.exports={...K,make,new_rng:rng};
