'use strict';
// Step328: fixed letter gates, exact step317 CG8 as a separate replication.
const OLD=require('../marathon18_late_resync_20261029/encoders.cjs'),REF=require('../lf_family_joint_card_20261029/encoders.cjs'),crypto=require('crypto'),fs=require('fs');
const ids=n=>Array.from({length:n},(_,i)=>i),G=()=>JSON.parse(fs.readFileSync(__dirname+'/GATES.json'));
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([328000000,...tags])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function key(id,b,trial){
 if(['LF4','K0'].includes(id))return REF.key(id,b,trial);
 const gate=G().books[trial%9].gates[id],k={...OLD.key('RA12',b,trial),id,trial,H:0,gate};
 k.actions=k.actions.map((u,a)=>gate.includes(a)?u:k.S.slice());return k;
}
function initial(k){return {D:k.deck.slice(),B:ids(k.deck.length),h:Array(k.H||0).fill(0),last:-1};}
function bank(k,x){
 const P=x.D.slice(),A=k.read.length;
 if(k.H){const z=x.h.reduce((s,a)=>s+a,0);for(let a=0;a<A;a++)P[k.read[a]]=x.D[k.read[((z-a)%A+A)%A]];}
 const p=P.indexOf(x.last);if(k.read.includes(p))[P[p],P[k.spare]]=[P[k.spare],P[p]];
 return P;
}
function step(k,x,a){const P=bank(k,x),c=P[k.read[a]];if(c===x.last)throw Error('double');return {c,x:{D:k.actions[a].map(p=>x.D[p]),B:x.B.slice(),h:k.H?x.h.slice(1).concat(a):[],last:c}};}
function engine(k){if(['LF4','K0'].includes(k.id))return REF.engine(k);
 const kk={...k,spare:ids(k.deck.length).find(p=>!k.read.includes(p))};
 return {codec(seq,decode=false,keep=false){let x=initial(kk),out=[],guards=0,states=[];for(const v of seq){const P=bank(kk,x),a=decode?kk.read.findIndex(p=>P[p]===v):v;if(a<0||a>=kk.read.length)throw Error('decode');const z=step(kk,x,a);guards+=P[kk.read[a]]!==x.D[kk.read[a]];out.push(decode?a:z.c);x=z.x;if(keep)states.push(JSON.parse(JSON.stringify(x)));}return {out,guards,states};}};
}
function toyKey(id,N,A){
 const gates=G(),rank=ids(A),r=id==='CG8'?null:gates.residue_sets[id];let gate;
 if(id==='CG8')gate=rank.filter(a=>a%4===3);
 else if(r)gate=rank.filter(a=>r.includes(a%8));
 else if(id==='TOP50')gate=rank.slice(0,A===2?1:1);
 else if(id==='RARE50')gate=rank.slice(A===2?1:A===3?1:2);
 else gate=rank;
 const S=ids(N);for(let a=0;a<A;a++)[S[a],S[a+A]]=[S[a+A],S[a]];
 const actions=rank.map(a=>{const p=S.slice();if(gate.includes(a)){const r=(a+1)%A;[p[r],p[r+A]]=[p[r+A],p[r]];}return p;});
 return {id,N,A,trial:328010000+N*10+A,deck:ids(N),read:rank,S,actions,H:id==='LF4'?3:0,spare:A,gate};
}
module.exports={key,engine,toyKey,initial,bank,step,rng};
