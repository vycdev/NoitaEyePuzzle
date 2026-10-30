'use strict';
const E=require('../marathon18_late_resync_20261029/encoders.cjs'),crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([283000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function key(id,b,trial){
 if(id==='TB3')return E.key('TB3',b,trial);
 const core=E.key('RA12',b,trial),match=/K(\d+)W(\d+)/.exec(id),k={...core,id,trial,K:match?+match[1]:0,H:match?+match[2]:12};
 const R=new Set(k.read),pairs=[];
 for(const pool of [k.regionF,k.regionN])for(let i=0;i<pool.length;i++)for(let j=i+1;j<pool.length;j++)if(R.has(pool[i])||R.has(pool[j]))pairs.push([pool[i],pool[j]]);
 k.chart_pairs=[];
 // A single shared prefix-coupled tape per letter; repeated letters reuse the same key.
 for(let a=0;a<k.read.length;a++){const r=rng('sparse',trial,a);k.chart_pairs.push(ids(k.K).map(()=>pairs[r.below(pairs.length)]));}
 k.legal_chart_pairs=pairs.length;return k;
}
function engine(k){
 if(k.id==='TB3')return E.engine(k);
 const A=k.read.length,spare=ids(83).find(x=>!k.read.includes(x));
 function provisional(D,h){let Q=ids(83);for(const a of h)if(a<A)for(const [x,y] of k.chart_pairs[a])[Q[x],Q[y]]=[Q[y],Q[x]];return Q.map(p=>D[p]);}
 function codec(seq,decode=false){let D=k.deck.slice(),h=Array(k.H).fill(A),last=-1,guards=0;const out=[];
  for(const v of seq){const P=provisional(D,h),pos=P.indexOf(last);if(k.read.includes(pos)){[P[pos],P[spare]]=[P[spare],P[pos]];guards++;}
   const a=decode?k.read.findIndex(p=>P[p]===v):v;if(a<0||a>=A)throw Error('decode');const c=P[k.read[a]];if(c===last)throw Error('double');out.push(decode?a:c);last=c;
   D=k.actions[a].map(p=>D[p]);h=h.concat(a).slice(-k.H);
  }return {out,guards};
 }return {codec,provisional};
}
module.exports={key,engine};
