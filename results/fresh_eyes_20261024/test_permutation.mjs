import {rng,shuffle,summarize,empiricalP,out} from './analysis_common.mjs';
import {trimmed,conditionalShuffle} from './null_helpers.mjs';
import {scanIsomorphs} from './isomorph_null.mjs';
const rand=rng(424242),N=1000,actual=scanIsomorphs(trimmed),controls=[];
for(let i=0;i<N;i++)controls.push(scanIsomorphs(trimmed.map(a=>conditionalShuffle(a,rand))));
const prng=rng(7654321),source=[...Array.from({length:27},(_,i)=>i),0,4,9,13,2,6,17],p=shuffle(Array.from({length:83},(_,i)=>i),prng),q=shuffle(Array.from({length:83},(_,i)=>i),prng);
await out('targeted_isomorph_results.json',{N,seed:424242,actual,summary:summarize(controls.map(x=>x.maxRepeats)),hits:controls.filter(x=>x.maxRepeats>=actual.maxRepeats).length,pHigh:empiricalP(actual.maxRepeats,controls.map(x=>x.maxRepeats)),planted:scanIsomorphs([source.map(x=>p[x]),source.map(x=>q[x])]),caution:'Supports structured relabeling of repeated material; does not identify a permutation update rule or prove equal plaintext.'});
