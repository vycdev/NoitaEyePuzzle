import {rng,shuffle,uniformSeq,keys,seqs,out} from './analysis_common.mjs';
import {aliasComponents,overlapPairTest} from './constraint_diagnostics.mjs';
const isos=JSON.parse(await (await import('node:fs/promises')).readFile(new URL('isomorphs.json',import.meta.url),'utf8'));
const selected=[isos[0],isos[1],isos[2],isos.find(m=>m.a==='west1'&&m.b==='east2'&&m.length===28)];
const mappings=selected.map(m=>[...new Map(m.x.map((v,i)=>[v,m.y[i]])).entries()]);
const rand=rng(824917),N=1000,aliasNull=[],overlapNull=[];
for(let q=0;q<N;q++){const randomMappings=mappings.map(m=>{const u=shuffle(Array.from({length:83},(_,i)=>i),rand),v=shuffle(Array.from({length:83},(_,i)=>i),rand);return m.map((_,i)=>[u[i],v[i]]);});aliasNull.push(aliasComponents(randomMappings)[0].length);overlapNull.push(overlapPairTest(seqs.map(a=>uniformSeq(a.length-1,rand,true))).distinctAssignablePairs);}
const source=Array.from({length:1000},()=>Math.floor(rand()*27));
function cyclicAliases(source){const phase=Array.from({length:27},()=>Math.floor(rand()*3));return source.map(c=>{const v=3*c+phase[c];phase[c]=(phase[c]+1)%3;return v;});}
const emitted=[cyclicAliases(source),cyclicAliases(source),cyclicAliases(source)];
const plantedMaps=emitted.slice(1).map(y=>[...new Map(emitted[0].map((v,i)=>[v,y[i]])).entries()]);
const allowed=[];for(let a=0;a<10;a++)for(let b=0;b<10;b++)if(a!==b&&!(a===0&&b>=1&&b<=7))allowed.push([a,b]);
let vertex=0,walk=[];for(let i=0;i<10000;i++){const options=allowed.map((e,i)=>[e,i]).filter(([e])=>e[0]===vertex);const [edge,index]=options[Math.floor(rand()*options.length)];walk.push(index);vertex=edge[1];}
const {summarize}=await import('./analysis_common.mjs');
await out('targeted_constraint_results.json',{seed:824917,N,selected:selected.map(m=>({a:m.a,b:m.b,i:m.i,j:m.j,length:m.length,distinct:m.distinct,repeats:m.repeats})),homophone:{actualComponents:aliasComponents(mappings),perMapLargest:mappings.map(m=>aliasComponents([m])[0]),randomLargestComponent:summarize(aliasNull),plantedLargestComponent:aliasComponents(plantedMaps)[0].length,plantedComponentSizes:aliasComponents(plantedMaps).map(a=>a.length),interpretation:'If aligned isomorphs represent equal source units and fixed homophone classes, all edges x->y must remain within one source class. A 75-label connected component contradicts three aliases per source unit.'},overlappingPairs:{actual:overlapPairTest(seqs.map(a=>a.slice(1))),randomDistinctAssignablePairs:summarize(overlapNull),planted:{alphabet:allowed.length,observed:new Set(walk).size,result:overlapPairTest([walk])},interpretation:'A static injective symbol->ordered-pair code requires R(previous)=L(next). All 166 endpoints collapse, forcing all 83 symbols to denote the same pair.'}});
