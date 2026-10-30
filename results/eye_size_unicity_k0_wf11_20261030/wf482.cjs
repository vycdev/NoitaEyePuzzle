'use strict';
// Import the original frozen generator unchanged. No data/source module is loaded.
const fs=require('fs'),K=require('../wf_corner_confirmation_v3_20261030/keys437.cjs');
const rows=[];
for(const n of [4,5,6,7,8,9,10,11,12]){
 let k,err=null;try{k=K.make('WF11',3,482000000+n,n);}catch(e){err=String(e.message);}
 // Independent dimension-scaled geometry construction, using the written 437 rule.
 const m=Math.floor((n-1)/2),mod=(x)=>((x%m)+m)%m,acts=[];
 for(let a=0;a<3;a++){let t=Array.from({length:n},(_,i)=>i),hole=new Set([mod(1+Math.floor(a/3))]);let active=Array.from({length:m},(_,j)=>mod(2+j)).filter(x=>!hole.has(x));for(let rail=0;rail<2;rail++)for(let j=0;j<active.length;j++){let step=rail?-1:1;t[2*active[j]+rail]=2*active[(j+step+active.length)%active.length]+rail;}if(a===0)t=Array.from({length:n},(_,i)=>i);if(a===2){let v=[];t.forEach((x,i)=>v[x]=i);t=v;}acts.push(t.map(x=>(x+1)%n));}
 const read=[0,2,4],range=read.every(x=>x<n),witness=[];
 for(let a=0;a<3;a++)for(let b=0;b<3;b++)if(acts[a][read[b]]===read[a])witness.push({a,b,site:read[b],image:read[a]});
 const legal=range&&witness.length===0;let physical=0;
 if(legal){for(let trial=0;trial<32;trial++){let d=Array.from({length:n},(_,i)=>i),loc=d.slice(),last=-1;for(let j=0;j<60;j++){let a=(trial+j*j+7*j)%3,c=d[read[a]];if(c===last)throw Error('double');if(read.indexOf(loc[c])!==a)throw Error('decode');let inv=[];acts[a].forEach((x,i)=>inv[x]=i);d=acts[a].map(x=>d[x]);loc=loc.map(x=>inv[x]);last=c;physical++;}}}
 if(k&&JSON.stringify(k.actions)!==JSON.stringify(acts))throw Error('independent action mismatch');
 if(k&&JSON.stringify(k.read)!==JSON.stringify(read))throw Error('reader mismatch');
 if(n===5&&err!=='universal no-double')throw Error('expected original rejection missing');
 rows.push({N:n,A:3,original_error:err,read,readers_in_range:range,no_double_witnesses:witness,legal,K_eff:legal?1:0,independent_actions_agree:k?true:null,physical_characters:physical,small_deck_parameter_count:1,selector_choices:[0,1,2]});
}
fs.writeFileSync(process.argv[2],JSON.stringify({rows,interpretation:'K_eff=0 means empty legal support, not zero-bit usable key; N<83 fixes affine deck alpha=1,beta=0; A3 fixes every action choice.'},null,2)+'\n');
