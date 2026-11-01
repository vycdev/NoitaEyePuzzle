process.stderr.write('797_CONSUMER_ENTRY\n');
'use strict';
const fs=require('fs');
const B=4294967296,below=(u,n)=>Math.floor((u/B)*n),branch=u=>below(u,1e9)/1e9<.015673386;
function run(f){
 const {S,read,WF,WN,W,words}=f,N=S.length;
 if(WF.length<2||WN.length<2||new Set(WF.concat(WN)).size!==WF.length+WN.length||W.length!==new Set(W).size||W.some(x=>!WF.concat(WN).includes(x)))return {domain:'INVALID_DOMAIN'};
 const T=Array.from({length:N},(_,i)=>i),pairs=[];
 for(let j=0;j<24;j+=3){const x=W[below(words[j],W.length)],cross=branch(words[j+1]);const pool=WF.includes(x)?(cross?WN:WF):(cross?WF:WN),ys=pool.filter(y=>y!==x),y=ys[below(words[j+2],ys.length)];if(y===undefined)throw Error('undefined');pairs.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}
 const U=T.map(p=>S[p]),loc=T.map((_,t)=>T.indexOf(t));
 return {domain:'VALID',pairs,T,loc,accepted:read.map(r=>!read.some(p=>U[p]===r))};
}
let lo=0,hi=B;while(lo<hi){let m=Math.floor((lo+hi)/2);if(branch(m))lo=m+1;else hi=m;}
const threshold={h:lo,before:below(lo-1,1e9),at:below(lo,1e9),cross_before:branch(lo-1),cross_at:branch(lo),c_hex:Buffer.from(new Float64Array([.015673386]).buffer).toString('hex')};
const rows=JSON.parse(fs.readFileSync(0,'utf8')).map(run);
process.stdout.write(JSON.stringify({threshold,rows})+'\n');
