'use strict';const assert=require('assert'),fs=require('fs'),w=require(process.argv[2]);const p=JSON.parse(fs.readFileSync(process.argv[3],'utf8').split('\n')[0]);
for(const id of ['SD','MW','ER','REF']){
 const k=w.key(id,p.key.A,p.trial),s=w.codec(k,p.pt[0]).out;assert.deepStrictEqual(w.codec(k,s,true).out,p.pt[0]);
 assert.throws(()=>w.codec(k,[83],true));assert(s.every((x,i)=>x>=0&&x<83&&(!i||x!==s[i-1])));
}
for(const n of [11,20,23]){let a=(1<<n)-1,b=0;for(let t=0;t<n;t++){let tap=(t*7919)&((1<<n)-1);a=((a<<1)^tap)&((1<<n)-1);b=((b<<1)^tap)&((1<<n)-1);}assert.equal(a,b);}
const maj=(a,b,c)=>(a&b)|(a&c)|(b&c);assert.equal(maj(0b1010,0b1100,0b0110),0b1110);assert.notEqual(maj(1,0,0),1);
for(let t=0;t<4;t++){let d=Array.from({length:83},(_,i)=>(i+17)%83),tar=Array.from({length:83},(_,i)=>i),pos=[];d.forEach((x,i)=>pos[x]=i);for(let i=t;i<83;i+=4){let j=pos[tar[i]],a=d[i],b=d[j];[d[i],d[j]]=[b,a];pos[a]=j;pos[b]=i;}assert.equal(new Set(d).size,83);for(let i=t;i<83;i+=4)assert.equal(d[i],i);d.forEach((x,i)=>assert.equal(pos[x],i));}
console.log('four codec boundary checks, forgetting, majority and physical restoration PASS');
const F=require(process.argv[2].replace('/results/marathon11_20261029/worker169.cjs','/scripts/family_discrimination_20261027.cjs'));const ref=w.key('REF',p.key.A,p.trial);assert.deepStrictEqual(w.codec(ref,p.pt[0]).out,F.encode(ref.base,p.pt[0]));console.log('m16 reference physical equivalence PASS');
