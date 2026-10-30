const fs=require('fs'),W=require('./generated/worker621.cjs');let out=[];
for(const n of [24,25]){
 let seed=654900024; function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%83;} let S=Array.from({length:9},()=>Array.from({length:100},()=>rnd()));
 const motif=Array.from({length:n+5},(_,i)=>i%(n-1));
 for(let j=0;j<3;j++)for(let t=0;t<motif.length;t++)S[j][30+t]=(motif[t]+j*27)%83;
 out.push({n,S,H:W.canonical(S)});
}
fs.writeFileSync(__dirname+'/generated/controls/triangles.json',JSON.stringify(out));
