'use strict';
// Post-seal source-copy control; reads no held-out answers until all fits seal.
const fs=require('fs'),path=require('path'),vm=require('vm'),crypto=require('crypto');
const OUT=__dirname,ROOT=path.resolve(OUT,'../..');
const original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'&&/\/scratch\/|\/data\/derived\/|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(path.resolve(p)))throw Error('forbidden');return original.call(this,p,...args);};
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
const ref='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029/worker.cjs';
const source=fs.readFileSync(ref,'utf8');
// Evaluate precisely the historical ids/sha/rand/shuffle/makeKey definitions,
// changing only the frozen namespace. Historical packet/metrics never execute.
const begin=source.indexOf('const ids='),end=source.indexOf('function codec(');
let factory=source.slice(begin,end).replace('[109000000,','[123000000,');
const context=vm.createContext({R,K,crypto});
vm.runInContext(factory+'\nthis.referenceKey=makeKey;',context);
const jobs=JSON.parse(fs.readFileSync(OUT+'/JOBS.json'));
const rows=[];
for(const q of jobs){
 const p=JSON.parse(fs.readFileSync(OUT+'/generated/solver_worktree/'+q.id+'.packet.json'));
 const actual=JSON.parse(fs.readFileSync(OUT+'/generated/evaluator/'+q.id+'.json')).key;
 const expected=context.referenceKey(q,p.A);
 for(const [x,y] of [['D','deck'],['r','read'],['S','S'],['U','actions']])R.eq(actual[x],expected[y]);
 rows.push({id:q.id,cell:q.cell,exact_reference_factory_fields:true});
}
fs.writeFileSync(OUT+'/FACTORY_CONTROL.json',JSON.stringify({reference:ref,namespace_only_change:true,cases:rows},null,2)+'\n',{flag:'wx'});
console.log(JSON.stringify({exact_cases:rows.length}));
