'use strict';
// Fixed read bank; only action-site geometry is translated. No input/output fit.
const K=require('./keys426.cjs'),crypto=require('crypto');
const FAMILIES=['BG','DG','SF','SL','WF','CG','RF','AP','NT','SP'];
const mod=(x,n)=>(x%n+n)%n,ids=K.ids;
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([437000000,...tags])).digest().readUInt32LE(0);return{below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function cycle(p,sites,step=1){if(!sites.length)return;let old=sites.map(x=>p[x]);sites.forEach((x,i)=>p[x]=old[mod(i+step,sites.length)]);}
function rawtape(p){let z=ids(p.length),ps=[];for(let i=0;i<p.length;i++)if(z[i]!==p[i]){let j=z.indexOf(p[i]);[z[i],z[j]]=[z[j],z[i]];ps.push([i,j]);}return ps;}
function geom(f,n,a,A,B){
 const m=Math.floor((n-1)/2),p=ids(n),small=n<83;
 const hole=small?(A?1:0):(A?5:13),offset=small?(B?1:0):(B?8:0),g=mod((small?0:24)+offset,m);
 for(let rail=0;rail<2;rail++){
  let at=g,holes=ids(hole).map(j=>mod(at+j,m)),active;
  if(f==='DG'){at=mod(g+(rail?Math.max(1,Math.floor(m/3)):0),m);holes=ids(hole).map(j=>mod(at+j,m));}
  if(f==='WF'){at=mod(g+Math.floor(a/3),m);holes=ids(hole).map(j=>mod(at+j,m));}
  if(f==='CG'){at=mod(g+(a*a+3*a)%7,m);holes=ids(hole).map(j=>mod(at+j,m));}
  if(f==='SP'){holes=ids(hole).map(j=>mod(g+2*j,m));}
  active=ids(m).map(j=>mod(g+hole+j,m)).filter(x=>!holes.includes(x));
  if(f==='SL'){let z=[];for(let j=0;j<Math.ceil(active.length/2);j++){z.push(active[j]);if(j!==active.length-1-j)z.push(active[active.length-1-j]);}active=z;}
  if(f==='SF'){let cut=Math.floor(active.length/2);cycle(p,active.slice(0,cut).map(x=>2*x+rail),rail?-1:1);cycle(p,active.slice(cut).map(x=>2*x+rail),rail?1:-1);}
  else if(f==='RF'){for(let j=0;j<Math.floor(active.length/2);j++){let x=2*active[j]+rail,y=2*active[active.length-1-j]+rail;[p[x],p[y]]=[p[y],p[x]];}}
  else if(f==='NT'){for(let j=0;j+2<active.length;j+=3)cycle(p,active.slice(j,j+3).map(x=>2*x+rail),rail?-1:1);}
  else cycle(p,active.map(x=>2*x+rail),f==='AP'?1:(rail?-1:1));
 }
 return p;
}
function power(p,e){if(e<0){p=K.inverse(p);e=-e;}let q=ids(p.length);for(let j=0;j<e;j++)q=q.map(x=>p[x]);return q;}
function make(id,alphabet,trial,n=83){
 if(id==='OR0')return K.make(id,alphabet,trial);
 const z=/^([A-Z]+)([01])([01])$/.exec(id);if(!z||!FAMILIES.includes(z[1]))throw Error('id '+id);
 const [_,f,al,bl]=z,A=+al,B=+bl,r=rng('key',f,alphabet,trial,n),alpha=n===83?1+r.below(82):1,beta=n===83?r.below(83):0;
 const deck=ids(n).map(x=>(alpha*x+beta)%n),read=ids(alphabet).map(a=>2*a),S=ids(n).map(x=>(x+1)%n),choices=[],T=[];
 for(let a=0;a<alphabet;a++){
  const g=geom(f,n,a,A,B);let c=a<3?a:(f==='RF'?r.below(2):1+r.below(2));choices.push(c);
  // Identity, generator, inverse for anchors. RF uses identity/generator only.
  let e=c===0?0:c===1?1:-1;if(f==='RF')e=c%2;
  T.push(power(g,e));
  if(n===83&&a>=3){let other=power(g,f==='RF'?1-c:(c===1?-1:1));if(JSON.stringify(T[a])===JSON.stringify(other))throw Error('noninjective letter choice');}
 }
 const actions=T.map(p=>p.map(x=>S[x])),tapes=T.map(rawtape);
 for(let a=0;a<alphabet;a++)if(read.some(x=>actions[a][x]===read[a]))throw Error('universal no-double');
 return{id:'K0',family:f,H:0,deck,read,S,actions,tapes,choices,params:{alpha,beta,A,B,public_geometry:true},guard_universally_inactive:true};
}
module.exports={...K,make,geom,rawtape,rng,FAMILIES};
if(require.main===module){const fs=require('fs'),out=[];for(const n of [7,8,9])for(const f of FAMILIES)for(const A of [0,1])for(const B of [0,1])out.push({id:f+A+B,N:n,key:make(f+A+B,3,437030000,n)});fs.writeFileSync(process.argv[2],JSON.stringify(out)+'\n');}
