// Post-completion comparison only: historical sampler never supplies new null draws.
'use strict';
const fs=require('fs'),path=require('path');
const N=require('./selection_matched_families_null_20261028.cjs'),R=require('./related_text_models_20261025.cjs');
const OUT=path.join(R.ROOT,'results/selection_matched_families_20261028'),GEN=path.join(OUT,'generated');
R.assert(fs.existsSync(path.join(OUT,'NULL_COMPLETION.json')),'compare only after independent production ends');
const M=require('./idea_marathon_5_20261028.cjs'),S=N.read(path.join(R.ROOT,'results/idea_marathon_5_20261028/generated/INPUT.json'));
const A=N.read(path.join(GEN,'NULL_STARTS.json')).allowed;
let trace=0;
for(let trial=0;trial<16;trial++){
 const seed=202610281942+900000000+trial*1009,old=M.nullPacket(S,'ii',R.A.rng(seed),4096),r=R.A.rng(seed),sampler=new N.Sampler(S,A,R.ids(83),r);
 for(let q=0;q<4096;q++){const a=r.below(83),b=r.below(83),u=sampler.inverse[a],v=sampler.inverse[b];if(a!==b&&A[u][b]&&A[v][a]){sampler.P[u]=b;sampler.P[v]=a;sampler.inverse[a]=v;sampler.inverse[b]=u;}}
 R.eq(sampler.P,old.audit.permutation);const fresh=sampler.draw();R.eq(fresh.S,old.S);
 const H=require('./isomorph_selection_matched_20261028.cjs').detect(fresh.S).canonical,z=M.stage1stats(H);
 R.eq(N.stats(H),{extra:z.extra,extra5:z.extra5,max_offsets:z.max_offsets,total:z.total});
 trace++;
}
const mask=N.masks(S),total=S.map(s=>{const c=Array(83).fill(0);s.forEach(x=>c[x]++);return c;});
function fullFeasible(P){for(let i=0;i<9;i++){const demand=Array(83).fill(0),fixed=[];for(let t=0;t<S[i].length;t++)if(mask.fixed[i][t]||mask.block[i][t]){fixed[t]=mask.fixed[i][t]?S[i][t]:P[S[i][t]];demand[fixed[t]]++;}
 if(demand.some((n,a)=>n>total[i][a]))return false;for(let t=1;t<S[i].length;t++)if(fixed[t]!==undefined&&fixed[t-1]!==undefined&&fixed[t]===fixed[t-1])return false;}return true;}
const saved=N.read(path.join(GEN,'NULL_CHECKS.json')),r=R.A.rng(202610281942+910000000);let feasible=0;
for(let i=0;i<1024;i++){let P=saved[i%saved.length].P.slice();for(let k=0;k<i%12;k++){let a=r.below(83),b=r.below(83);[P[a],P[b]]=[P[b],P[a]];}const graph=P.every((a,u)=>!!A[u][a]),full=fullFeasible(P);R.assert(graph===full,'allowed graph differs from direct protected demand');feasible+=full;}
N.put(path.join(OUT,'INDEPENDENT_NULL_AUDIT.json'),{status:'PASS',historical_trace_comparisons:trace,each_trace_proposals:4096,exact_P_residual_packets_and_endpoint_counts:true,graph_vs_full_demand_checks:1024,feasible_test_permutations:feasible,
 historical_sampler_loaded_only_after_production_completion:true,production_null_draws_from_old_sampler:0,clock:N.clock('stage1 independent comparison audit checkpoint')});
console.log(JSON.stringify({status:'PASS',trace,graph_checks:1024,feasible}));
