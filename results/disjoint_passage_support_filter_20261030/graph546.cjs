'use strict';
// Graph statistics do not inspect keys, plaintext or target files.
const ids=n=>Array.from({length:n},(_,i)=>i),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function components(edges,n=83){
 const adj=ids(n).map(()=>new Set());for(const [a,b] of edges){adj[a].add(b);adj[b].add(a);}
 const seen=new Set(),out=[];
 for(let v=0;v<n;v++)if(!seen.has(v)){const q=[v];seen.add(v);for(let j=0;j<q.length;j++)for(const w of adj[q[j]])if(!seen.has(w)){seen.add(w);q.push(w);}out.push(q.sort((a,b)=>a-b));}
 return out.sort((a,b)=>b.length-a.length||a[0]-b[0]);
}
const edgekey=(a,b)=>a<b?a+','+b:b+','+a;
function graph(H,blocks=null,n=83){
 const supports=new Map();
 for(let i=0;i<H.length;i++)for(const [a,b] of H[i].arrows){
  if(!Number.isInteger(a)||a<0||a>=n||!Number.isInteger(b)||b<0||b>=n)throw Error('label');
  const k=edgekey(a,b);if(!supports.has(k))supports.set(k,new Set());supports.get(k).add(i);
 }
 const all=[...supports.keys()].map(s=>s.split(',').map(Number)),multi=[...supports].filter(([k,s])=>s.size>=2).map(([k])=>k.split(',').map(Number));
 const ca=components(all,n),cb=components(multi,n);
 return {a:ca[0].length,b:cb[0].length,components_a:ca.map(x=>x.length),components_b:cb.map(x=>x.length),passages:H.length,unique_edges:all.length,multi_edges:multi.length,c:blocks?all.filter(([a,b])=>blocks[a]!==blocks[b]).length:null,c_multi:blocks?multi.filter(([a,b])=>blocks[a]!==blocks[b]).length:null,support_histogram:[...supports.values()].reduce((o,s)=>(o[s.size]=(o[s.size]||0)+1,o),{})};
}
function trace(k,pt,start=null){
 if(k.id==='K0'){
  let d=(start||k.deck).slice(),out=[];
  for(const a of pt){out.push(d);d=k.actions[a].map(p=>d[p]);}return out;
 }
 let s=(start||k.initial).slice(),out=[];
 for(const a of pt){out.push(s);s=s.map((x,j)=>k.voices[j].mul[x][k.steps[a][j]]);}return out;
}
function covariance(k,s,t){
 const p=Array(83).fill(-1);
 if(k.id==='K0'){for(let i=0;i<83;i++)p[s[i]]=t[i];}
 else for(let j=0;j<k.voices.length;j++){
  const g=k.voices[j],d=g.mul[t[j]][g.inv[s[j]]];
  for(let x=0;x<g.n;x++)p[k.D[g.offset+x]]=k.D[g.offset+g.mul[d][x]];
 }
 if(new Set(p).size!==83||p.includes(-1))throw Error('covariance not permutation');return p;
}
function blocklabels(k){
 if(k.id==='K0')return Array(83).fill(0);
 const b=Array(83).fill(-1);k.voices.forEach((g,j)=>{for(let x=0;x<g.n;x++)b[k.D[g.offset+x]]=j;});return b;
}
function anatomy(k,pt,S,H,starts=null){
 const ts=pt.map((p,i)=>trace(k,p,starts?starts[i]:null)),blocks=blocklabels(k),G=[],A=[],details=[];
 let guaranteed=0,accidental=0,cross=0,equalInput=0,commonPassages=0,partialPassages=0;
 for(let index=0;index<H.length;index++){
  const h=H[index],p0=covariance(k,ts[h.i][h.start],ts[h.j][h.other_start]),witness=new Set(),local=new Set();let whole=true;
  for(let r=0;r<h.length;r++){
   const i=h.start+r,j=h.other_start+r,x=S[h.i][i],y=S[h.j][j];
   if(pt[h.i][i]!==pt[h.j][j]){whole=false;continue;}
   const p=covariance(k,ts[h.i][i],ts[h.j][j]);
   if(p[x]!==y)throw Error('equal-input covariance failed');
   local.add(x+','+y);if(same(p,p0))witness.add(x+','+y);
  }
  const gs=[],as=[],dc=[];
  for(const [x,y] of h.arrows){
   const ok=p0[x]===y&&witness.has(x+','+y),cb=blocks[x]!==blocks[y],loc=local.has(x+','+y);
   if(ok&&cb)throw Error('guaranteed edge crosses blocks');
   if(ok){guaranteed++;gs.push([x,y]);}else{accidental++;as.push([x,y]);}
   cross+=cb;equalInput+=loc;
   dc.push({x,y,guaranteed:ok,cross_block:cb,equal_input_witness:loc});
  }
  if(whole&&as.length)throw Error('common passage not fully guaranteed');
  commonPassages+=whole;partialPassages+=gs.length>0&&as.length>0;
  G.push({arrows:gs});A.push({arrows:as});details.push({index,whole_common_plaintext:whole,edges:dc});
 }
 const z=graph(H,blocks);
 return {...z,guaranteed_edges:guaranteed,accidental_edges:accidental,cross_block_arrow_occurrences:cross,equal_input_witness_edges:equalInput,whole_common_passages:commonPassages,partial_passages:partialPassages,guaranteed_graph:graph(G,blocks),accidental_graph:graph(A,blocks),details};
}
module.exports={ids,same,components,edgekey,graph,trace,covariance,blocklabels,anatomy};
