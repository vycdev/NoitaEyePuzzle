'use strict';
// Fixed-action two-factor priors. No source or output is consulted.
const K=require('./keys406.cjs'),OLD=require('./keys419.cjs'),crypto=require('crypto');
const FAMILIES=['DS','FL','IC','GS','ZW','OR','AP','NT','DB','SA'];
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([426000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
const mod=(x,n)=>(x%n+n)%n;
function unique(v,m){let s=[];for(let x of v){x=mod(x,m);while(s.includes(x))x=(x+1)%m;s.push(x);}return s;}
function cycle(p,v,reverse=false){if(reverse)v=v.slice().reverse();const old=v.map(x=>p[x]);v.forEach((x,i)=>p[x]=old[(i+1)%v.length]);}
function scaffold(n,b){const m=Math.floor((n-1)/2);let d=b?7:1;if(n<83){d=b?m-1:1;while(d>1&&gcd(d,m)!==1)d--;}
 const order=[];for(let i=0;i<m;i++)order.push(2*i,2*mod(d*i,m)+1);for(let i=2*m;i<n;i++)order.push(i);let Q=K.ids(n);order.forEach((x,i)=>Q[x]=order[(i+1)%n]);return Q;}
function gcd(a,b){while(b){let c=a%b;a=b;b=c;}return a;}
function generator(f,n,a,hi){const m=Math.floor((n-1)/2),p=K.ids(n),tri=(v,rail,rev=false)=>cycle(p,unique(v,m).map(x=>2*x+rail),rev),h=mod(5*a,m),modules=Math.min(hi?2:1,Math.floor(m/3));
 if(f==='DS')for(let j=0;j<modules;j++)for(let r=0;r<2;r++)tri([h+11*j,h+11*j+1,h+11*j+4],r);
 else if(f==='FL'){const lines=[[0,1,3],[1,2,4],[2,3,5],[3,4,6],[4,5,0],[5,6,1],[6,0,2]];for(let j=0;j<(hi?2:1);j++)for(let r=0;r<2;r++)tri(lines[(a+j)%7].map(x=>7*Math.floor(h/7)+x),r,r===1);}
 else if(f==='IC'){for(let r=0;r<2;r++){const vs=[[h,h+1,h+2],[h+2,h+3,h+4]];if(r===1)vs.reverse();for(let j=0;j<(hi?2:1);j++)tri(vs[j],r,r===1);}}
 else if(f==='GS'||f==='DB'){let off=f==='GS'?[0,1,4,9,15,22,32,34]:[0,1,2,3,4,5,6,7],v=unique(off.slice(0,Math.min(hi?8:4,2*Math.floor(m/2))).map(x=>h+x),m);for(let r=0;r<2;r++)for(let j=0;j<v.length;j+=2){let x=2*v[j]+r,y=2*v[j+1]+r;[p[x],p[y]]=[p[y],p[x]];}}
 else if(f==='ZW')for(let j=0;j<modules;j++){let x=mod(a*a+3*a+13*j,m);tri([x,2*x+1,-3*x-1],0);tri([-x,-2*x-1,3*x+1],1,true);}
 else if(f==='OR'||f==='AP'||f==='SA'){let sz=Math.min(hi?5:3,m),at=f==='SA'?h:0;for(let r=0;r<2;r++)cycle(p,K.ids(sz).map(j=>2*mod(at+j,m)+r),f==='OR'&&r===1);}
 else if(f==='NT')for(let j=0;j<modules;j++)for(let r=0;r<2;r++)tri([h+3*j,h+3*j+1,h+3*j+2],r);
 else throw Error('family '+f);
 return p;
}
function permutation(f,n,a,hi,choice){const g=generator(f,n,a,hi);if(choice===0)return K.ids(n);if(choice===1)return g;return K.inverse(g);}
function make(id,A,trial){if(id==='OR0')return OLD.make(id,A,trial);let z=/^([A-Z]+)([01])([01])$/.exec(id);if(!z||!FAMILIES.includes(z[1]))throw Error('arm '+id);
 const [_,f,ah,bh]=z,high=+ah,B=+bh,r=rng('key',f,trial,A),alpha=1+r.below(82),beta=r.below(83),deck=K.ids(83).map(x=>(alpha*x+beta)%83),read=K.ids(A).map(a=>2*a),S=scaffold(83,B),choices=[],T=[];
 for(let a=0;a<A;a++){let c=a<3?a:(['GS','DB'].includes(f)?r.below(2):1+r.below(2));choices.push(c);let p=permutation(f,83,a,high,c);T.push(p);if(a>=3){let v=permutation(f,83,a,high,['GS','DB'].includes(f)?1-c:3-c);if(JSON.stringify(v)===JSON.stringify(p))throw Error('noninjective choice '+id+' '+a);}}
 const tapes=T.map(K.tape),actions=T.map(p=>p.map(x=>S[x]));for(let a=0;a<A;a++)if(read.some(x=>actions[a][x]===read[a]))throw Error('raw no-double');
 return {id:'K0',H:0,family:f,deck,read,S,actions,tapes,choices,params:{alpha,beta,A:high,B,public_geometry:true},guard_universally_inactive:true};
}
module.exports={...K,make,scaffold,generator,permutation,new_rng:rng,FAMILIES};
