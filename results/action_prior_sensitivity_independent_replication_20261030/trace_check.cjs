'use strict';
// Instrument the historical definition without changing its random calls.
const fs=require('fs'),Module=require('module'),I=require('./independent.cjs');let s=fs.readFileSync(__dirname+'/generated/original_engine.cjs','utf8');
s=s.replace('const actions=[];for(let a=0;a<A;a++){let T, pairs;do{','const actions=[], traces=[];for(let a=0;a<A;a++){let T, pairs, attempts=0, all=[];do{attempts++;');
s=s.replace('}}while(read.some(p=>S[T[p]]===read[a]));','}all.push(pairs);}while(read.some(p=>S[T[p]]===read[a]));');
s=s.replace('T=ids(83);for(const [x,y] of pairs.slice(0,8))','traces.push({attempts,pairs,all}); T=ids(83);for(const [x,y] of pairs.slice(0,8))');
s=s.replace('return {read,deck,actions};','return {read,deck,actions,traces,S,regionF,regionN};');
const mod=new Module(__filename,module);mod.filename=__filename;mod.paths=module.paths;mod._compile(s,__filename);let original=mod.exports;
for(let A of [27,30])for(let j=0;j<16;j++){let trial=378000000+j,x=I.factory(trial,A),y=original.key(trial,A);for(const [a,b,name] of [[x.shuffle,y.S,'shuffle'],[x.f,y.regionF,'regionF'],[x.n,y.regionN,'regionN'],[x.wrong.attempts,y.traces.map(t=>t.attempts),'attempts'],[x.wrong.recipes,y.traces.map(t=>t.pairs),'accepted swaps'],[x.wrong.trials,y.traces.map(t=>t.all),'every rejected and accepted draw']])if(JSON.stringify(a)!==JSON.stringify(b))throw Error(name+' '+A+' '+j)}console.log('32 keys: exact shuffle, regions, all accepted and rejected 16-swap recipes');
