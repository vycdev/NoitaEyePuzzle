'use strict';
const fs=require('fs'),W=require('./worker.cjs');
const lines=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse).filter(x=>x.id==='T0'), out=[];
for(let index=0;index<32;index++){
 let S=lines[index%8].S, a=index%9, b=(a+1+Math.floor(index/9))%9, found=null;
 let d=0;while(d<Math.min(S[a].length,S[b].length)&&S[a][d]===S[b][d])d++;
 for(let i=Math.max(25,d+9);i<=d+32&&i<Math.min(S[a].length,S[b].length)&&!found;i++){
  if(S[a][i]===S[b][i]||S[a][i]===S[b][i-1]||S[a][i]===S[b][i+1])continue;
  let T=S.map(s=>s.slice());T[b][i]=S[a][i];let before=W.measure(S),after=W.measure(T);
  if(after.S2!==before.S2&&after.E8!==before.E8)found={S:T,at:i,before,after};
 }
 if(!found)throw Error('fixture cannot inject '+index);
 out.push({index,kind:'unchanged',S,metrics:W.measure(S)});out.push({index,kind:'injected',S:found.S,at:found.at,metrics:W.measure(found.S),expected_delta_S2:found.after.S2-found.before.S2,expected_delta_early:found.after.early-found.before.early});
}
W.writeRows(process.argv[3],out);
