'use strict';
const M=require('./machines722.cjs');
const assert=require('assert');
const arms=['UP','DOWN'].flatMap(d=>[3,4,6,8,12].map(m=>`${d}_SUM${m}`));
let cases=0,characters=0,wraps=0,ties=0,notriggers=0;
function independent(k,input,decode=false,start={q:0,h:0,z:0}){
 let {q,h,z}=start; let out=[];const inverse=Array(k.n);for(let i=0;i<k.n;i++)inverse[k.deck[i]]=i;
 for(const x of input){let a=decode?(inverse[x]-q-h+k.n*2)%k.n:x;assert(a>=0&&a<k.A);out.push(decode?a:k.deck[(q+h+a)%k.n]);let t=(z+a)%k.m;let f=k.direction==='UP'?a>=h:a<=h;q=(q+k.A+(f?t:0))%k.n;h=a;z=f?0:t;}return out;
}
function test(k,word,start={q:0,h:0,z:0}){
 const p=M.codec(k,word,false,start),ref=independent(k,word,false,start);assert.deepStrictEqual(p.out,ref);assert.deepStrictEqual(independent(k,p.out,true,start),word);assert.deepStrictEqual(M.codec(k,p.out,true,start).out,word);
 let s={...start};for(let i=0;i<word.length;i++){let a=word[i],v=(s.z+a)%k.m,fire=k.direction==='UP'?a>=s.h:a<=s.h;wraps+=s.z+a>=k.m;ties+=a===s.h;notriggers+=!fire; if(i){let inc=(p.out[i]-p.out[i-1]+k.n)%k.n;assert(inc>0&&inc<=2*k.A+k.m-2);}s=M.step(k,s,a);}cases++;characters+=word.length;
}
for(const id of arms){let m=+id.split('SUM')[1];for(const A of [27,30]){let k=M.key(id,83,A);assert.equal(k.m,m);assert(2*A+m-2<83);let x=17;for(let t=0;t<300;t++){let word=[];for(let i=0;i<100;i++){x=(Math.imul(x,1664525)+1013904223)>>>0;word.push(x%A);}test(k,word);}
 let f=[8,4,0,9],g=[7,3,2,9],w=(x)=>Array(24).fill(9).concat(x,Array(4).fill(9),x,Array(13).fill(9));let one=w(f),two=w(g);if(id.startsWith('DOWN')){one=one.map(x=>A-1-x);two=two.map(x=>A-1-x);}let s=M.codec(k,one).out,t=M.codec(k,two).out,mask=s.map((x,i)=>+(x===t[i])).join('');assert.equal(mask,'1'.repeat(24)+'0'.repeat(4)+'1'.repeat(4)+'0'.repeat(4)+'1'.repeat(13));test(k,one);test(k,two);
 for(let c=0;c<A;c++){let seen=new Set(),state={q:0,h:0,z:0};for(let j=0;j<85;j++){let out=M.codec(k,[c],false,state);if(j>=2)seen.add(out.out[0]);state=out.state;}assert.equal(seen.size,83);}
 }}
for(const id of arms){let m=+id.split('SUM')[1],A=3,n=19,k=M.key(id,n,A);assert.equal(k.m,m);for(let q=0;q<n;q++)for(let h=0;h<A;h++)for(let z=0;z<m;z++){for(let a=0;a<A;a++)for(let b=0;b<A;b++)test(k,[a,b],{q,h,z});}}
console.log(JSON.stringify({status:'PASS',arms,cases,characters,aggregate_wraps:wraps,ties,no_trigger_steps:notriggers,witness_masks:20,native_constant_traversals:570,toy_prime:19,limitations:'Independent implementation shares the key object; exhaustive toy test uses A=3 and N=19. Not a full reporting control.'},null,2));
