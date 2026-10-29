'use strict';
// Independent face->location representation, explicit slot loops and canonicalisers.
const ids=n=>Array.from({length:n},(_,i)=>i);
function inv(p){const q=[];p.forEach((v,i)=>q[v]=i);return q;}
function step(k,x,a){
 const N=k.deck.length,A=k.read.length,L=inv(x.D),Z=inv(x.B),q=k.read[k.H?((x.h.reduce((s,v)=>s+v,0)-a)%A+A)%A:a],spare=k.spare;
 // Build each face's provisional physical location, then apply last-face exclusion.
 const loc=L.map(p=>k.id==='DD4'?Z[p]:p),last=x.last;
 let site=q;
 if(last>=0&&k.read.includes(loc[last])){if(q===loc[last])site=spare;else if(q===spare)site=loc[last];}
 const c=loc.indexOf(site),U=inv(k.actions[a]);let D=inv(L.map(p=>U[p])),B=x.B.slice();
 function normalize(D,mode){
  const w=k.window.slice(0,mode==='SC3'?3:4),v=w.map(p=>D[p]),r=k.rank;let z=[];
  if(mode==='SC3'){z=v.slice();for(let i=0;i<z.length;i++)for(let j=i+1;j<z.length;j++)if(r[z[j]]<r[z[i]])[z[j],z[i]]=[z[i],z[j]];}
  if(mode==='BP4'||mode==='CD4'){const even=[],odd=[];for(const c of v)(r[c]%2?odd:even).push(c);if(mode==='CD4')even.reverse();z=even.concat(odd);}
  if(mode==='PX4'){z=v.slice();for(let i=0;i+1<z.length;i+=2)if(r[z[i]]>r[z[i+1]])[z[i],z[i+1]]=[z[i+1],z[i]];}
  if(mode==='OR4'||mode==='DH4'){
   const all=[];for(let s=0;s<v.length;s++)all.push(v.map((_,i)=>v[(s+i)%v.length]));
   if(mode==='DH4')for(let s=0;s<v.length;s++)all.push(v.map((_,i)=>v[(s-i+v.length)%v.length]));
   z=all[0];for(const candidate of all){for(let j=0;j<z.length;j++){if(r[candidate[j]]===r[z[j]])continue;if(r[candidate[j]]<r[z[j]])z=candidate;break;}}
  }
  const out=D.slice();for(let i=0;i<w.length;i++)out[w[i]]=z[i];return out;
 }
 if((['SC3','OR4','DH4'].includes(k.id)&&a===0)||(k.id==='BP4'&&a%2===0)||(k.id==='PX4'&&a%2===1)||(k.id==='CD4'&&k.rank[c]%2===0))D=normalize(D,k.id);
 if(k.id==='RK0'&&a===0)D=k.deck.slice();
 if(k.id==='DD4'){const BL=inv(x.B);B=inv(BL.map(p=>U[p]));if(a===0)B=normalize(B,'BP4');}
 return {x:{D,B,h:k.H?x.h.slice(1).concat(a):[],last:c},c};
}
module.exports={step};
