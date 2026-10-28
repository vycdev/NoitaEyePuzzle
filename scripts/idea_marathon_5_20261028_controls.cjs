// Target-free sampler controls; no raw Eye input read.
'use strict';
const fs=require('fs'),path=require('path'),M=require('./idea_marathon_5_20261028.cjs'),R=require('./related_text_models_20261025.cjs'),F=require('./family_discrimination_20261027.cjs');
function summary(a){a=a.slice().sort((x,y)=>x-y);return {n:a.length,min:a[0],mean:a.reduce((x,y)=>x+y,0)/a.length,median:a[Math.floor(a.length/2)],max:a.at(-1)};}
function permutations(a){if(!a.length)return [[]];let out=[];for(let i=0;i<a.length;i++)for(let tail of permutations(a.slice(0,i).concat(a.slice(i+1))))out.push([a[i],...tail]);return out;}
M.clock('stage1 controls before target-free sampler audit');let rows=[];
for(let caseId=0;caseId<2;caseId++){let p=M.plantSource(800000+caseId),k=F.key('cycle83_swap1_100',p.c.alphabet.length,R.A.rng(71213+caseId),p.c),S=p.pt.map(x=>F.encode(k,x));
 for(let proposals of [512,1024,2048,4096,8192,16384,32768,65536]){let a=[];for(let trial=0;trial<32;trial++)a.push(M.nullPacket(S,'ii',R.A.rng(71317+caseId*100000+proposals*37+trial*113),proposals).audit);rows.push({caseId,proposals,accepted:summary(a.map(x=>x.accepted_proposals)),changed:summary(a.map(x=>x.changed_block_positions)),shuffle_attempts:summary(a.map(x=>x.shuffle_attempts))});}
}
// A complete labelled-token enumeration certifies uniform permutation/rejection on a tiny multiset.
let weights=new Map();for(let a of permutations([0,1,1,2])){let z=[0,...a];if(z.every((x,t)=>!t||x!==z[t-1])){let key=z.join(',');weights.set(key,(weights.get(key)||0)+1);}}
R.assert(weights.size>0&&new Set(weights.values()).size===1);
M.put('SAMPLER_CONTROLS.json',{status:'PASS',synthetic_packets:2,draws:512,chains_per_packet:8,proposal_counts:rows.map(x=>x.proposals).slice(0,8),rows,tiny_uniform_rejection:{legal_numeric_sequences:weights.size,identical_labelled_preimage_count:[...weights.values()][0],weights:Object.fromEntries(weights)},limitations:'4096-proposal production family is an independent finite-chain generative null. Longer-chain controls audit sensitivity, not a proof of uniform constrained permutations, irreducibility or stationarity. No tuning/replacement of production counts or null law.'});
M.clock('stage1 sampler controls checkpoint');M.mechanisms();
// A separate chart for each copied window gives different maps at several offsets in one pair.
{
 const D=require('./isomorph_selection_matched_20261028.cjs'),r=R.A.rng(M.SEED+610000000),charts=R.ids(6).map(()=>R.shuffle(R.ids(83),r)),inverse=charts.map(g=>R.ids(83).map(x=>g.indexOf(x))),motif=R.ids(27).concat([2,7,11]);
 let S=[60,180,110].map(n=>{let s=[];for(let t=0;t<n;t++){let x=r.below(82);if(t&&x>=s[t-1])x++;s.push(x);}return s;}),fixed=S.map(s=>s.map(()=>false));
 function insert(i,at,chart){motif.forEach((x,k)=>{S[i][at+k]=charts[chart][x];fixed[i][at+k]=true;});}
 insert(0,30,0);[10,50,90,130].forEach((at,k)=>insert(1,at,k+1));insert(2,70,5);
 for(let i=0;i<S.length;i++)for(let t=1;t<S[i].length;t++)if(S[i][t]===S[i][t-1]){let q=fixed[i][t]?t-1:t;R.assert(!fixed[i][q]);S[i][q]=R.ids(83).find(x=>(q===0||x!==S[i][q-1])&&(q+1===S[i].length||x!==S[i][q+1]));}
 let H=D.detect(S).canonical,offsets=[...new Set(H.filter(h=>h.i===0&&h.j===1).map(h=>h.offset))],expected=[-20,20,60,100];R.assert(expected.every(x=>offsets.includes(x)));R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])));
 const transition=(a,b)=>R.ids(83).map(x=>charts[b][inverse[a][x]]);let closures=[],commutators=[];for(let k=1;k<=4;k++){let ab=transition(0,k),bc=transition(k,5),ac=transition(0,5);closures.push(R.ids(83).filter(x=>bc[ab[x]]===ac[x]).length);commutators.push(R.ids(83).filter(x=>bc[ab[x]]!==ab[bc[x]]).length);}R.assert(closures.every(x=>x===83)&&commutators.every(x=>x>0));
 M.put('CONTEXT_WINDOW_ENCODER.json',{status:'PASS',law:'Emit supplied context chart g_context(source token); padding rejects adjacent doubles. Fixed motif copied to four target contexts, independently labelled. No Eye geometry/label/key fitted.',expected_offsets:expected,detected_offsets:offsets,distinct_full_transition_maps:new Set(R.ids(4).map(k=>transition(0,k+1).join(','))).size,closure_counts:closures,commutator_failure_counts:commutators,all_no_doubles:true,ciphertext:S,charts,detected_passages:H});M.clock('stage3 distinct-window chart encoder checkpoint');
}
