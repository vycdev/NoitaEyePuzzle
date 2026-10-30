'use strict';
const fs=require('fs'),W=require('./worker735.cjs'),F=require('./generated/closure/constructions599.cjs'),ids=F.ids,same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);let tests=[],chars=0;
for(const [N,A]of [[13,6],[17,7],[31,11],[83,27],[83,30]])for(let trial=735000200;trial<735000208;trial++){
 const k=W.key('IRREG_R6_3',{deck:ids(N)},A,trial,N),B=new Set(k.read);
 if(k.dose!==6)throw Error('strength');
 for(const U of [k.S,...k.actions]){if(new Set(U).size!==N||k.read.some(x=>B.has(U[x])))throw Error('bank separation');}
 for(const tape of k.tapes){if(tape.length!==6||new Set(tape.flat()).size!==12)throw Error('six disjoint swaps');}
 let r=W.rng('cert',N,A,trial),word=ids(160).map(()=>r.below(A)),z=W.codec(k,word);if(!same(W.codec(k,z.out,true).out,word)||z.out.some((x,i)=>i&&x===z.out[i-1]))throw Error('codec');chars+=word.length;
 let start1={D:ids(N),q:ids(3).map(()=>r.below(A)),h:[],last:0},start2={D:F.shuffle(ids(N),r),q:ids(3).map(()=>r.below(A)),h:[],last:1};let prefix=word.slice(0,3),s1=W.codec(k,prefix,false,start1).state,s2=W.codec(k,prefix,false,start2).state;
 if(!same(s1.q,s2.q))throw Error('queue settling');let sigma=[];s1.D.forEach((x,i)=>sigma[x]=s2.D[i]);let c1=W.codec(k,word.slice(3),false,s1),c2=W.codec(k,word.slice(3),false,s2);if(!same(c1.out.map(x=>sigma[x]),c2.out))throw Error('covariance');
 // Any bank pair separated by3 gives an exact odd-gap return during the3 blank commits.
 const x=k.read.find(x=>B.has((x-3+N)%N));let odd=null;
 if(x!==undefined){let a0=k.read.indexOf(x),a1=0,a2=0,shift=a0+1+a1+1+a2+1,target=k.read.indexOf((x-3+N)%N),a3=(target-shift%A+A)%A,w=[a0,a1,a2,a3],o=W.codec(k,w).out;if(o[0]!==o[3])throw Error('odd witness');odd={word:w,outputs:o};}
 tests.push({N,A,trial,bank:k.read,actions:k.actions.length,odd_gap3_witness:odd,roundtrip:true,no_doubles:true,covariant_after:3});
}
fs.writeFileSync(__dirname+'/LEGALITY.json',JSON.stringify({status:'PASS',proof:'THEORY.md',characters:chars,tests},null,2)+'\n');
