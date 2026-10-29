const w=require('./worker.cjs'), F=require('./factory.cjs');
let n=0;for(let i=0;i<2;i++)for(const d of w.assignments()){
 const full=w.source(359000000,i,d,Array(9).fill(160));
 for(const lens of [w.lengths,w.lengths.slice().reverse()]){
  const crop=w.source(359000000,i,d,lens);F.eq(crop.pt,full.pt.map((x,j)=>x.slice(0,lens[j])));n++;
 }
}console.log(JSON.stringify({alphabet_depth_crop_source_checks:n}));
