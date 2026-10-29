'use strict';
// Shared step105 source/key factory and transcript reconstruction only; no transition/decoder.
const fs=require('fs'),crypto=require('crypto');
const L='/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/';
const Q=require(L+'s2_robust_null_20261029.cjs'),K=require(L+'mixing_dial_flatness_20261029.cjs'),R=require(L+'related_text_models_20261025.cjs'),F=require(L+'family_discrimination_20261027.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function make(trial){
 const p=Q.source(trial,'A'),A=p.alphabet.length,m=20,k=K.makeKey(m,A,trial),r=R.A.rng(202610290543+400000000+trial*109),base=F.key('cycle83_swap1_100',A,r,{alphabet:'x'.repeat(A)}),pairs=[];
 for(let a=0;a<A;a++){let T,ps;do{T=ids(83);ps=[];for(let j=0;j<m;j++){let x=r.below(83),y=r.below(82);if(y>=x)y++;ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}}while(base.read.some(p=>base.S[T[p]]===base.read[a]));R.eq(T.map(p=>base.S[p]),k.actions[a]);pairs.push(ps);}
 const seed=crypto.createHash('sha256').update(JSON.stringify([105000000,'favorites',trial])).digest().readUInt32LE(0);
 return {trial,pt:p.pt,book:p.book,key:{...k,pairs,favorites:shuffle(ids(83),R.A.rng(seed)).slice(0,41),trial,m}};
}
const trials=JSON.parse(fs.readFileSync(process.argv[2]));const fd=fs.openSync(process.argv[3],'wx');for(const t of trials)fs.writeSync(fd,JSON.stringify(make(t))+'\n');fs.closeSync(fd);
