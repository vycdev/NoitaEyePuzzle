'use strict';
// Task-owned adapter: historical statistics are imported without alteration.
const fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'../..'),L1='/Users/vycdev/code/NoitaEyePuzzle';
const [mode,src,dst]=process.argv.slice(2);
// Read the expressly authorized Eye input before the historical synthetic-read guard.
const spec=JSON.parse(fs.readFileSync(src,'utf8'));
const raw=mode==='eye'?JSON.parse(fs.readFileSync(ROOT+'/data/derived/messages.json','utf8')):null;
const B=require(L1+'/scripts/b_decomposition_20261029.cjs');
const Q=require(ROOT+'/scripts/post_divergence_returns_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
function measure(S,p){
 const base=Q.score(S,['S2']),C=S.map((s,i)=>{const c=Array(83).fill(0);for(const x of s.slice(p.open[i]))c[x]++;return c;});
 const n=C.map(c=>c.reduce((a,b)=>a+b,0)),N=n.reduce((a,b)=>a+b,0);
 const pairs=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let cross=0;for(let a=0;a<83;a++)cross+=2*(C[i][a]-n[i]/83)*(C[j][a]-n[j]/83);
  const z=base.rows.find(z=>z.i===i&&z.j===j);
  pairs.push({i,j,C6:83*cross/N,S2:z?z.count:0,opportunities:z?z.end-z.start:0});
 }
 const cuts={};
 for(const cut of p.cuts){
  const kept=R.ids(9).filter(i=>!cut.remove.includes(i)),rows=base.rows.filter(z=>kept.includes(z.i)&&kept.includes(z.j));
  const z=B.measure(S.map((s,i)=>kept.includes(i)?s:[]),{open:p.open},['C6']);
  cuts[cut.id]={...z,S2:rows.reduce((s,z)=>s+z.count,0),opportunities:rows.reduce((s,z)=>s+z.end-z.start,0),N:kept.reduce((s,i)=>s+n[i],0)};
 }
 const messages=R.ids(9).map(i=>({i,name:p.names[i],S2:pairs.reduce((s,z)=>s+(z.i===i||z.j===i?z.S2/2:0),0),C6:pairs.reduce((s,z)=>s+(z.i===i||z.j===i?z.C6/2:0),0)}));
 return {cuts,pairs,messages};
}
if(mode==='eye'){
 const S=R.NAMES.map(n=>raw.messages[n].values.slice(1));
 fs.writeFileSync(dst,JSON.stringify({S,...measure(S,spec),raw_reads:1})+'\n',{flag:'wx'});
}else if(mode==='batch'){
 const out=fs.openSync(dst,'wx');let done=0;
 for(const input of spec.inputs){
  for(const line of fs.readFileSync(input.packets,'utf8').trim().split('\n')){
   const q=JSON.parse(line),label=input.kind==='c3'?q.arm:q.law;
   if(!input.laws.includes(label))continue;
   const cohort=input.prefix+label;
   fs.writeSync(out,JSON.stringify({cohort,trial:q.trial,...measure(q.S,spec)})+'\n');
   if(++done%256===0)process.stderr.write(JSON.stringify({done})+'\n');
  }
 }
 fs.closeSync(out);
}else if(mode==='edited'){
 fs.writeFileSync(dst,JSON.stringify(spec.packets.map(q=>({...q,values:measure(q.S,spec)})))+'\n',{flag:'wx'});
}else throw Error(mode);
