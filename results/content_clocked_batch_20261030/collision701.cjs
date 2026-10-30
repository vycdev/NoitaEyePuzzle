'use strict';
const fs=require('fs'),out=[];
for(const A of [27,30])for(const m of [2,24]){
 const triples=[];for(let a=0;a<A-1;a++)for(let b=0;b<a;b++)for(let c=0;c<b;c++)triples.push([a,b,c]);
 const counts=Array(m).fill(0);for(const v of triples)counts[(v[0]+v[1]+v[2]+A-1)%m]++;
 let collision=0,restricted=0;for(const u of triples)for(const v of triples){if((u[0]+u[1]+u[2]-v[0]-v[1]-v[2])%m!==0)continue;collision++;if(u[0]!==v[0]&&u[0]+u[1]!==v[0]+v[1]&&u[1]+u[2]!==v[1]+v[2]&&u[2]!==v[2])restricted++;}
 out.push({A,m,source_law:'Two independent uniform triples conditional on both strictly descending below shared prior/final trigger A-1. Final trigger is common; internal frames stay open.',triples:triples.length,aggregate_counts:counts,distinct_aggregates:counts.filter(x=>x).length,collision_numerator:collision,conditional_denominator:triples.length**2,conditional_collision:collision/triples.length**2,restricted_mask_fork_numerator:restricted,conditional_restricted_fork:restricted/triples.length**2,unconditional_triple_pair_denominator:A**6,unconditional_restricted_fork_given_shared_boundary:restricted/A**6,two_independent_restricted_forks_conditional:(restricted/triples.length**2)**2});
}
fs.writeFileSync(__dirname+'/COLLISION_CENSUS.json',JSON.stringify({status:'PASS',rows:out,not_the_natural_source:true},null,2)+'\n');
