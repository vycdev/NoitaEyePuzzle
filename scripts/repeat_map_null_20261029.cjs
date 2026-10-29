'use strict';
const fs=require('fs'),X=require('./repeat_map_20261029.cjs');
const R=require('./related_text_models_20261025.cjs'),D=require('./isomorph_selection_matched_20261028.cjs');
const K=require('./selection_matched_families_null_20261028.cjs');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8')),SEED=202610290138;
function oracle(S){const hits=[],cuts=D.trimStarts(S);for(let i=0;i<S.length;i++)for(let lag=1;lag<S[i].length;lag++)for(let s=cuts[i];s+24+lag<=S[i].length;s++){
 let map=new Map(),rev=new Map(),e=s,ident=0;while(e+lag<S[i].length){let a=S[i][e],b=S[i][e+lag];if((map.has(a)&&map.get(a)!==b)||(rev.has(b)&&rev.get(b)!==a))break;map.set(a,b);rev.set(b,a);ident+=a===b;e++;}
 if(e-s<24||e-s-map.size<3||4*ident>e-s)continue;
 if(s>cuts[i]){let a=S[i][s-1],b=S[i][s+lag-1];if((!map.has(a)||map.get(a)===b)&&(!rev.has(b)||rev.get(b)===a))continue;}
 hits.push([i,s,e,lag]);
 }return hits;}
function controls(){const r=R.A.rng(SEED+17);let count=0,planted=0;for(let t=0;t<128;t++){
 const S=[R.ids(70).map(()=>r.below(20)),R.ids(65).map(()=>r.below(20))];
 if(t%2===0){const a=R.ids(26).map(()=>r.below(12)),perm=R.shuffle(R.ids(20),r);S[0].splice(1,26,...a);S[0].splice(39,26,...a.map(x=>perm[x]));planted++;}
 const sort=a=>a.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)));R.eq(sort(X.selfDetect(S).map(h=>[h.i,h.start,h.end,h.offset])),sort(oracle(S)));count++;
 }return {independent_self_oracle_packets:count,planted_relabelled_self_windows:planted,passed:true};}
function run(){X.frozen();X.clock('stage3_null_start');const before=Date.now(),checks=controls(),S=read(X.GEN+'/EYE_INPUT.json'),starts=read(X.GEN+'/NULL_STARTS.json'),H=D.detect(S).canonical,g=X.graph(S.map(s=>s.length),H),eye=X.selfDetect(S).map(h=>({...h,...X.implied(h,g)}));
 X.put('SELF_OBSERVED.json',{checks,all_hits:eye,total_self_hits:eye.length,fully_implied:eye.filter(h=>h.fully_implied).length,non_implied:eye.filter(h=>!h.fully_implied).length,completely_unlinked:eye.filter(h=>h.implied_positions===0).length});
 const fd=fs.openSync(X.GEN+'/SELF_NULL.jsonl','wx'),chains=[];
 for(let chain=0;chain<4;chain++){
  const r=R.A.rng(SEED+100000000+chain*1000003),sampler=new K.Sampler(S,starts.allowed,starts.starts[chain],r);sampler.advance(65536);
  for(let draw=0;draw<2048;draw++){
   if(draw%128===0){X.clock('stage3_chain_'+chain+'_draw_'+draw);R.assert((Date.now()-before)/1000<3600,'stage3 cap');}
   sampler.advance(256);const q=sampler.draw(),H=D.detect(q.S).canonical,g=X.graph(q.S.map(s=>s.length),H),hits=X.selfDetect(q.S),non=hits.filter(h=>!X.implied(h,g).fully_implied).length;
   fs.writeSync(fd,JSON.stringify({chain,draw,non_implied:non,total_self:hits.length,changed:q.changed,attempts:q.attempts,cross_passages:H.length})+'\n');
  }
  chains.push({chain,proposals:sampler.proposals,accepted:sampler.accepted,acceptance:sampler.accepted/sampler.proposals});X.clock('stage3_chain_'+chain+'_complete');
 }fs.closeSync(fd);X.put('NULL_COMPLETION.json',{N:8192,chains,seconds:(Date.now()-before)/1000,all_counts_openings_no_double_and_block_checks:true,checks});X.clock('stage3_sampling_complete');
}
if(require.main===module)run();module.exports={oracle,controls};
