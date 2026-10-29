'use strict';
const fs=require('fs'),{catalog,graph}=require('./measure.cjs');
const out=process.argv[2];let state=302000000;
function rnd(){state=(Math.imul(state,1664525)+1013904223)>>>0;return state}
let body=[];for(let i=0;i<64;i++)body.push(i%17);let other=body.map(x=>(x+25)%83);
let S=[body,other], H=catalog(S).H,base=graph(S,H).score;
let changed=other.slice();changed[30]=(changed[30]+1)%83;let damaged=[body,changed], dh=catalog(damaged).H;
let perm=S.map(s=>s.map(x=>(x*2+7)%83)), ph=catalog(perm).H, ps=graph(perm,ph).score;
let eq=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures'].every(k=>base[k]===ps[k]);
let fixture={namespace:302000000,body:S,damaged,permuted:perm,baseline_H:H.length,damaged_H:dh.length,permuted_H:ph.length,relabel_invariant:eq,carrier_changes_catalogue:H.length!==dh.length,empty_catalogue:catalog([[0,1,2],[3,4,5]]).H.length===0};
fs.writeFileSync(out,JSON.stringify(fixture));let z=JSON.parse(fs.readFileSync(out));if(!z.relabel_invariant||!z.carrier_changes_catalogue||!z.empty_catalogue)throw Error(JSON.stringify(z));console.log('fixture PASS',H.length,dh.length);
