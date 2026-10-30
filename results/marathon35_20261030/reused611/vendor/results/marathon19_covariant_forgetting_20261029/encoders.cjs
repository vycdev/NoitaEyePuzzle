'use strict';
const SP=require('../sparse_delay_chart_20261029/encoders.cjs'),E=require('../marathon18_late_resync_20261029/encoders.cjs'),crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i),CLASSES=['LF4','GC4','AG8','SH8','RS8','DS8','CT5','ME4','CY4','MJ8','BP4','MA8'];
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([295000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(x,r){x=x.slice();for(let j=x.length-1;j>0;j--){let t=r.below(j+1);[x[j],x[t]]=[x[t],x[j]];}return x;}
function attach(k){
 const A=k.read.length,r=rng('reader-key',k.trial),R=new Set(k.read),pairs=[];
 for(const pool of [k.regionF,k.regionN])for(let i=0;i<pool.length;i++)for(let j=i+1;j<pool.length;j++)if(R.has(pool[i])||R.has(pool[j]))pairs.push([pool[i],pool[j]]);
 k.reader_pairs=ids(Math.max(A,32)).map(()=>pairs[r.below(pairs.length)]);k.M=pairs.length;
 k.order=shuffle(ids(A),r);k.mark=k.order[0];k.mark2=k.order[1];k.rank=ids(A).map(a=>k.order.indexOf(a));
 k.code=ids(A).map(a=>k.rank[a]%2);k.mask=ids(A).map(a=>15^(1<<(k.rank[a]%4)));k.charge=ids(A).map(a=>k.rank[a]%16);
 k.class_pairs=[0,1].map(c=>{let ar=k.read.filter((p,a)=>k.code[a]===c);return ar.length<2?null:[ar[0],ar[1]];});
 return k;
}
function key(id,b,trial){
 if(!CLASSES.includes(id))return SP.key(id,b,trial);
 return attach({...E.key('RA12',b,trial),id,trial,H:id==='LF4'||id==='GC4'?3:8});
}
function initial(k){return {h:[],h0:[],h1:[],active:0,reg:k.id==='ME4'?15:0,prev:-1,held:k.read.length};}
function advance(k,z,a){
 const A=k.read.length,H=k.H,old=z.prev;z={...z,h:z.h.slice(),h0:z.h0.slice(),h1:z.h1.slice()};
 if(k.id==='AG8'){if(a===old)z.held=a;}
 if(k.id==='CT5')z.reg=Math.min(31,Math.floor(z.reg/2)+k.charge[a]);
 if(k.id==='ME4')z.reg=a===k.mark?15:(z.reg&k.mask[a]);
 if(k.id==='CY4')z.reg=k.code[a]===0?(z.reg+1)%4:(z.reg===3?0:z.reg);
 if(k.id==='BP4')z.reg=((z.reg<<1)^k.rank[a])&15;
 if(k.id==='DS8'){
  z.h0=z.h0.concat(a).slice(-4);z.h1=z.h1.concat(a).slice(-4);
  if(a===k.mark){z.active=0;z.h1=[];}
  if(a===k.mark2){z.active=1;z.h0=[];}
 }
 z.h=z.h.concat(a).slice(-H);if(k.id==='RS8'&&a===k.mark)z.h=[];
 z.prev=a;return z;
}
function frame(k,z){
 const N=k.deck.length,A=k.read.length,Q=ids(N),swap=pair=>{if(pair){const [x,y]=pair;[Q[x],Q[y]]=[Q[y],Q[x]];}},tape=a=>{if(a>=0&&a<k.reader_pairs.length)swap(k.reader_pairs[a]);};
 if(k.id==='LF4'){
  // UPDATED tuple: a + (sum previous three - 2a) = sum previous three - a.
  const g=z.h.reduce((s,a)=>s+a,0)%A;for(let a=0;a<A;a++)Q[k.read[a]]=k.read[(g-a+A)%A];
 }else if(k.id==='GC4'){
  // Candidate-dependent UPDATED bit is constant inside each class. Supports disjoint.
  const parity=z.h.reduce((s,a)=>s+k.code[a],0)%2;
  for(let c=0;c<2;c++)if((parity+c)%2)swap(k.class_pairs[c]);
 }else if(k.id==='AG8'){if(z.held<A)tape(z.held);}
 else if(k.id==='SH8'){
  let dwell=0;for(let j=z.h.length-1;j>=0&&z.h[j]===z.prev;j--)dwell++;
  for(const a of z.h.slice(0,Math.max(0,z.h.length-dwell)))tape(a);
 }else if(k.id==='RS8'){for(const a of z.h)tape(a);}
 else if(k.id==='DS8'){for(const a of z.active?z.h1:z.h0)tape(a);}
 else if(k.id==='CT5'||k.id==='CY4'||k.id==='BP4')tape(z.reg);
 else if(k.id==='ME4'){for(let b=0;b<4;b++)if((z.reg>>b)&1)tape(b);}
 else if(k.id==='MJ8'){
  const v=z.h.reduce((s,a)=>s+(k.code[a]?1:-1),0);if(v)tape(v>0?0:1);
 }else if(k.id==='MA8'){if(z.h.length)tape(z.h.reduce((x,a)=>k.rank[a]<k.rank[x]?a:x));}
 else throw Error('frame '+k.id);
 return Q;
}
function tick(k,s,a,decode=false){
 const Q=frame(k,s.z),P=Q.map(p=>s.D[p]),A=k.read.length,N=k.deck.length,spare=ids(N).find(x=>!k.read.includes(x));let guard=0;
 const pos=P.indexOf(s.last);if(k.read.includes(pos)){[P[pos],P[spare]]=[P[spare],P[pos]];guard=1;}
 if(decode)a=k.read.findIndex(p=>P[p]===a);if(a<0||a>=A)throw Error('decode');const c=P[k.read[a]];if(c===s.last)throw Error('double');
 return {value:decode?a:c,guard,state:{D:k.actions[a].map(p=>s.D[p]),last:c,z:advance(k,s.z,a)}};
}
function engine(k){
 if(!CLASSES.includes(k.id))return SP.engine(k);
 function codec(seq,decode=false){let s={D:k.deck.slice(),last:-1,z:initial(k)},guards=0,out=[];for(const a of seq){const t=tick(k,s,a,decode);s=t.state;out.push(t.value);guards+=t.guard;}return {out,guards};}
 return {codec};
}
module.exports={key,engine,attach,initial,advance,frame,tick,CLASSES,rng};
