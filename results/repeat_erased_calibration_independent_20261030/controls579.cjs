'use strict';
const assert=require('assert'),D=require('./detector579.cjs');
function oracle(S){let cuts=S.map((s,i)=>{let v=0;for(let j=0;j<i;j++){let k=0;while(k<s.length&&k<S[j].length&&s[k]===S[j][k])k++;v=Math.max(v,k)}return v}),H=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++)for(let d=1-S[i].length;d<S[j].length;d++){
  let lo=Math.max(0,-d,cuts[i],cuts[j]-d),hi=Math.min(S[i].length,S[j].length-d);
  const legal=(a,b)=>{let x=new Map(),y=new Map();for(let t=a;t<b;t++){let u=S[i][t],v=S[j][t+d];if((x.has(u)&&x.get(u)!==v)||(y.has(v)&&y.get(v)!==u))return false;x.set(u,v);y.set(v,u)}return true};
  for(let a=lo;a+24<=hi;a++)for(let b=a+24;b<=hi;b++)if(legal(a,b)&&(a===lo||!legal(a-1,b))&&(b===hi||!legal(a,b+1))){let n=b-a,k=new Set(S[i].slice(a,b)).size,eq=0;for(let t=a;t<b;t++)eq+=+(S[i][t]===S[j][t+d]);if(eq*4<=n&&n-k>=3)H.push({i,j,start:a,end:b,other_start:a+d,other_end:b+d,length:n,strength:n-k})}
 }return H;
}
let seed=579;function rnd(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n}
for(let q=0;q<60;q++){let A=Array.from({length:2},()=>Array.from({length:26+rnd(7)},()=>rnd(13)));if(q%3===0){A[1]=A[0].map(x=>(x+3)%13);A[1][rnd(A[1].length)]=rnd(13)}assert.deepStrictEqual(D.detect(A).H,oracle(A));}
console.log(JSON.stringify({short_array_oracles:60,status:'PASS'}));
