'use strict';
const crypto=require('crypto'),path=require('path'),O=path.resolve(__dirname,'../eye_map_source_20261030'),W=require(O+'/worker747.cjs'),F=require(O+'/generated/closure/constructions599.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),mod=(a,n)=>(a%n+n)%n;
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([756000000,...tags])).digest().readUInt32LE(0);return{below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
const comp=(p,q)=>q.map(x=>p[x]),inv=p=>{let z=[];p.forEach((v,i)=>z[v]=i);return z;};
const LAWS=['PAIR_ACTION','PAIR_QUEUE','SIGNED_WALK','EDGE_RECOIL3','BIRESIDUE','CONJUGATE_SAFE3','SLIDING_COMM3','LOCAL_DEFECT','STAGGERED_BRAID','EVENT_CLOCK3','RECOIL_HOLD3'];
function key(id,core,A,t,N=83){
 if(['K0','R_6_3','FRAME_PRODUCT_c32'].includes(id))return W.key(id,core,A,t);
 if(!LAWS.includes(id))throw Error('law');
 const base=N===83?W.key('R_6_3',core,A,t):F.make('SND',3,A,t,N,core.deck),I=ids(N),r=rng('key',id,t,N,A),X=I.filter(x=>x%2===0&&x<N-1),Y=I.filter(x=>!X.includes(x)),P=base.actions.map(u=>u.map(v=>mod(v-1,N)));
 return{id,kind:'OWN756',n:N,A,deck:core.deck.slice(),read:ids(A).map(a=>2*a),X,Y,P,C:I.map(x=>(x+1)%N),sign:ids(A).map(()=>r.below(2)?1:-1),e:ids(A).map(()=>ids(A).fill(0)),V:ids(3).map(()=>F.shuffle(X,r).reduce((p,v,i)=>(p[X[i]]=v,p),F.shuffle(Y,r).reduce((p,v,i)=>(p[Y[i]]=v,p),I.slice())))};
}
function finishKey(k,t){if(k.kind==='OWN756'){const r=rng('edges',k.id,t,k.n,k.A);for(let a=0;a<k.A;a++)for(let b=a+1;b<k.A;b++){let z=r.below(2)?1:-1;k.e[a][b]=z;k.e[b][a]=-z;}}return k;}
function codec(k,w,decode=false,start=null){
 if(k.kind!=='OWN756')return W.codec(k,w,decode,start);
 const I=ids(k.n),m=k.X.length,s=start?structuredClone(start):{D:k.deck.slice(),q:[-1,-1,-1],phase:0,last:-1,t:0};let out=[],guards=0,selected=0;
 const P=a=>a<0?I:k.P[a],comm=(p,q)=>comp(inv(p),comp(inv(q),comp(p,q)));
 for(const v of w){
  const h=s.q,r=h.reduce((z,a)=>z+(a<0?0:(k.id==='PAIR_QUEUE'||k.id==='RECOIL_HOLD3'?Math.floor(a/2):a)+1),0),scalar=['SIGNED_WALK','EDGE_RECOIL3','BIRESIDUE'].includes(k.id),extra=k.id==='BIRESIDUE'?h.reduce((z,a,i)=>z+(i+1)*(a<0?0:a),0):0;
  let sites=ids(k.A).map(a=>scalar?mod(s.phase+extra+2*a,k.n):2*mod(a+(k.id==='EVENT_CLOCK3'?0:r),m));
  let faces=sites.map(x=>s.D[x]),j=scalar?faces.indexOf(s.last):-1;
  if(j>=0){let spare=I.find(x=>!sites.includes(x));faces[j]=s.D[spare];guards++;}
  if(new Set(faces).size!==k.A||faces.includes(s.last))throw Error('unsafe bank '+JSON.stringify({id:k.id,n:k.n,A:k.A,t:s.t,j,sites,faces,last:s.last}));
  let a=decode?faces.indexOf(v):v;if(a<0||a>=k.A)throw Error('decode');let c=faces[a];out.push(decode?a:c);selected+=+(a===j);
  if(scalar){s.phase=mod(s.phase+(k.id==='EDGE_RECOIL3'?1+k.e[h[2]<0?0:h[2]][a]:k.sign[a]),k.n);}
  else{
   let z=P(a),b=h[2],c0=h[1];
   if(k.id==='PAIR_ACTION'||k.id==='PAIR_QUEUE'){let old=h[0];z=old<0?I:P(2*Math.floor(old/2));}
   if(k.id==='CONJUGATE_SAFE3'){let H=I.slice();for(const pool of[k.X,k.Y])for(let i=0;i<pool.length;i++)H[pool[i]]=pool[mod(i+r,pool.length)];z=comp(inv(H),comp(P(a),H));}
   if(k.id==='SLIDING_COMM3')z=comm(P(c0),comm(P(b),P(a)));
   if(k.id==='LOCAL_DEFECT'){z=I.slice();let x=mod(a+r,m),y=mod(x+1+a%5,m);[z[k.X[x]],z[k.X[y]]]=[z[k.X[y]],z[k.X[x]]];let v0=k.Y[x%k.Y.length],v1=k.Y[(y+1)%k.Y.length];[z[v0],z[v1]]=[z[v1],z[v0]];}
   if(k.id==='STAGGERED_BRAID')z=comp(P(a),comp(inv(P(b)),P(c0)));
   if(k.id==='EVENT_CLOCK3')z=k.V[s.t%3];
   const U=comp(k.C,z);s.D=U.map(x=>s.D[x]);
  }
  s.q=s.q.slice(1).concat(a);s.last=c;s.t++;
 }
 return{out,state:s,guards,selected_guards:selected};
}
module.exports={LAWS,ids,rng,comp,inv,key:(...a)=>finishKey(key(...a),a[3]),codec,same};
