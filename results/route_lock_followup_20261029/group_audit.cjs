'use strict';
// Any power of the common output-labelled cycle, not only the predicted delta.
const fs=require('fs'),path=require('path'),ROOT=path.resolve(__dirname,'../..');
const E=require(ROOT+'/scripts/marathon8b_encoders_20261029.cjs');
const mod=x=>(x%83+83)%83,groups={};
const ae=new Set(['6,7,67,70,34','7,8,33,32,33','7,8,67,65,33','1,2,28,33,28','6,8,67,68,30']);
for(const line of fs.readFileSync(__dirname+'/generated/mechanism_packets.jsonl','utf8').trim().split('\n')){
 const q=JSON.parse(line),k=E.key(q.id,q.language==='en'?27:30,q.trial),inv=[];k.L.forEach((x,i)=>inv[x]=i);
 if(q.H.some(h=>ae.has([h.i,h.j,h.start,h.other_start,h.length].join(','))))throw Error('unexpected exact A-E window; account for excluded pairs');
 const ds=q.H.map(h=>{const deltas=new Set(h.arrows.map(([a,b])=>mod(inv[b]-inv[a])));return deltas.size===1?[...deltas][0]:null;});
 const g=groups[q.id]??={passages:0,any_cyclic_map:0,predicted_cyclic_map:0,cyclic_pair_opportunities:0,cyclic_pair_failures:0,noncommuting_failures:0,noncommuting_map_pairs:0,noncyclic_involved_failure_pairs:0};
 g.passages+=q.H.length;g.any_cyclic_map+=ds.filter(x=>x!==null).length;g.predicted_cyclic_map+=q.mechanism.rows.filter(x=>x.cyclic).length;
 for(let i=0;i<q.H.length;i++)for(let j=0;j<i;j++){
  const f=new Map(q.H[i].arrows),h=new Map(q.H[j].arrows);let failures=0,opps=0;
  for(const [x,y] of f)if(h.has(x)){
   const u=h.get(y),v=f.get(h.get(x));if(u!==undefined&&v!==undefined){opps++;failures+=u!==v;}
  }
  g.noncommuting_failures+=failures;
  if(failures){g.noncommuting_map_pairs++;if(ds[i]===null||ds[j]===null)g.noncyclic_involved_failure_pairs++;}
  if(ds[i]!==null&&ds[j]!==null){g.cyclic_pair_opportunities+=opps;g.cyclic_pair_failures+=failures;}
 }
}
for(const g of Object.values(groups))if(g.cyclic_pair_failures!==0||g.noncommuting_map_pairs!==g.noncyclic_involved_failure_pairs)throw Error('cyclic group contradiction');
fs.writeFileSync(__dirname+'/GROUP_AUDIT.json',JSON.stringify({definition:'A partial arrow map is a restriction of any sigma_delta iff every arrow has the same inverse-L coordinate difference. This checks all delta, independently of the predicted start-state delta. No exact historical A-E pair occurs in these synthetic mechanism packets; all map pairs are counted.',encoders:groups},null,2)+'\n',{flag:'wx'});
