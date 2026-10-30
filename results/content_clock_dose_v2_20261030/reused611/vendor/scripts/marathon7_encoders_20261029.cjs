// Twelve supplied-key 83-symbol encoders; exact state-synchronous decoders.
'use strict';
const R=require('./related_text_models_20261025.cjs');
const mod=(x,n=83)=>(x%n+n)%n,ids=R.ids;
function makeKey(id,A,trial){
 const r=R.A.rng(202610297111+trial*179+id.charCodeAt(0)*100003+Number(id.slice(1))*900001);
 const perm=()=>R.shuffle(ids(83),r),letters=R.shuffle(ids(A),r);
 const k={id,A,lab:perm(),rotors:[perm(),perm(),perm()],phase:ids(3).map(()=>r.below(83)),notches:ids(3).map(()=>r.below(83)),steps:ids(A).map(()=>1+r.below(82)),sites:R.sample(ids(83),A,r),priority:perm(),letters,round:ids(8).map(()=>r.below(16)),chips:ids(83).map(()=>r.below(2)),notes:R.sample(ids(83),A,r),pattern:ids(16).map(()=>r.below(83)),initial:r.below(83)};
 k.pools=ids(A).map(()=>[]);k.lab.forEach((x,i)=>k.pools[i%A].push(x));return k;
}
function feistel(x,round,h){let L=x>>4,Rr=x&15;for(let j=0;j<6;j++){const bits=j%2?4:3,mask=(1<<bits)-1;[L,Rr]=[Rr,(L^((Rr*Rr+round[j]+h*(j+1))&mask))];}return (L<<4)|Rr;}
// Unequal 3/4-bit Feistel alternates widths; after six rounds the same7-bit domain.
function codec(k,input,decode=false){
 const {id,A}=k;let phase=k.phase.slice(),h=k.initial,prev=-1,coord=0,last=0,t=0,mat=[1,0,0,1];
 let chips=k.chips.slice(),counts=ids(A).map(()=>Array(A).fill(1)),nodes=[new Map()],node=0,cursor=Array(A).fill(0),voice=ids(8).map(i=>({pitch:k.notes[i%A],age:i,amp:1})),out=[];
 const rankTie=(a,b)=>k.letters.indexOf(a)-k.letters.indexOf(b);
 function mul(a,b){return [mod(a[0]*b[0]+a[1]*b[2]),mod(a[0]*b[1]+a[1]*b[3]),mod(a[2]*b[0]+a[3]*b[2]),mod(a[2]*b[1]+a[3]*b[3])];}
 function inv83(x){for(let j=1;j<83;j++)if(x*j%83===1)return j;throw Error('zero inverse');}
 for(const value of input){
  let order=ids(A),pool,letterMap=null;
  if(id==='L01'||id==='G01'){
   const ph=id==='L01'?h%82:k.rotors[0][coord]%82;
   pool=ids(82).map(j=>k.lab[mod(coord+1+mod(j+ph,82))]);
  }else if(id==='N01'||id==='N02'){
   letterMap=ids(A).map(a=>{
    const b=mod(a+h,A),p=k.pools[b];let c=cursor[b]%p.length;if(p[c]===prev)c=(c+1)%p.length;return p[c];
   });
  }else{
   let contacts;
   if(id==='R01')contacts=ids(83).map(x=>{for(let j=0;j<3;j++)x=mod(k.rotors[j][mod(x+phase[j])]-phase[j]);return x;});
   else if(id==='R02')contacts=ids(83).map(x=>{let z=x;do{z=feistel(z,k.round,h);}while(z>=83);return z;});
   else if(id==='L02')contacts=ids(83).sort((a,b)=>chips[b]-chips[a]||k.priority.indexOf(a)-k.priority.indexOf(b)).map(x=>mod(x+h));
   else if(id==='H01'){order=ids(A).sort((a,b)=>counts[last][b]-counts[last][a]||rankTie(a,b));contacts=ids(83).map(x=>mod(x+h));}
   else if(id==='H02'){const known=[...nodes[node].keys()];order=known.concat(k.letters.filter(x=>!nodes[node].has(x)));contacts=ids(83).map(x=>mod(x+node+h));}
   else if(id==='T01'){
    const energy=x=>voice.reduce((s,v)=>s+(v.amp+1)*(41-Math.min(mod(x-v.pitch),mod(v.pitch-x))),0);
    const energies=ids(83).map(energy);contacts=ids(83).sort((a,b)=>energies[b]-energies[a]||k.priority.indexOf(a)-k.priority.indexOf(b)).map(x=>mod(x+h));
   }else if(id==='T02')contacts=ids(83).map(x=>mod(x+k.pattern[t%16]+h));
   else if(id==='G02'){
    function project(x){const a=x===83?mat[0]:mod(mat[0]*x+mat[1]),b=x===83?mat[2]:mod(mat[2]*x+mat[3]);return b===0?83:mod(a*inv83(b));}
    contacts=ids(83).map(x=>{let y=project(x);if(y===83)y=project(y);return y;});
   }else throw Error('unknown encoder');
   R.eq(new Set(contacts).size,83);pool=contacts.map(x=>k.lab[x]).filter(x=>x!==prev);
  }
  let a=value;
  if(decode){const j=letterMap?letterMap.indexOf(value):pool.slice(0,A).indexOf(value);if(j<0)throw Error('ciphertext outside supplied bank');a=letterMap?j:order[j];}
  const rank=order.indexOf(a),y=letterMap?letterMap[a]:pool[rank];if(y===prev)throw Error('double');out.push(decode?a:y);
  if(id==='R01'){phase[0]=mod(phase[0]+k.steps[a]);if(phase[0]===k.notches[0])phase[1]=mod(phase[1]+1);if(phase[1]===k.notches[1])phase[2]=mod(phase[2]+1);}
  else if(id==='R02')h=mod(h+k.steps[a],128);
  else if(id==='L01')h=mod(h+k.steps[a],82);
  else if(id==='L02'){
   const stack=[];chips[k.sites[a]]+=1+a%3;stack.push(k.sites[a]);while(stack.length){const x=stack.pop();if(chips[x]<3)continue;const n=Math.floor(chips[x]/3);chips[x]-=3*n;for(const q of [x-1,x+1])if(q>=0&&q<83){chips[q]+=n;if(chips[q]>=3)stack.push(q);}}h=mod(h+a+1);
  }else if(id==='H01'){counts[last][a]++;last=a;h=mod(h+a+1);}
  else if(id==='H02'){if(nodes[node].has(a))node=nodes[node].get(a);else{nodes[node].set(a,nodes.length);nodes.push(new Map());node=0;}h=mod(h+1);}
  else if(id==='N01'||id==='N02'){const b=mod(a+h,A),p=k.pools[b];cursor[b]=(p.indexOf(y)+1)%p.length;h=id==='N01'?mod(h+a+1,A):mod(a+1,A);}
  else if(id==='T01'){voice.forEach(v=>v.age++);const i=a===A-1?voice.reduce((best,v,j)=>v.age>voice[best].age?j:best,0):t%8;voice[i]={pitch:k.notes[a],age:0,amp:a===A-1?0:1+a%7};h=mod(h+k.steps[a]);}
  else if(id==='T02')h=mod(h+1+a%3);
  else if(id==='G02'){const u=1+a%82,v=k.steps[a];mat=mul(mat,[1,u,v,mod(1+u*v)]);}
  coord=k.lab.indexOf(y);prev=y;t++;
 }
 return out;
}
function encode(id,p,trial){const k=makeKey(id,p.alphabet.length,trial),S=p.pt.map(s=>codec(k,s));S.forEach((s,i)=>R.eq(codec(k,s,true),p.pt[i]));return {S,key_hash:require('crypto').createHash('sha256').update(JSON.stringify(k)).digest('hex'),roundtrip:true};}
module.exports={makeKey,codec,encode};
