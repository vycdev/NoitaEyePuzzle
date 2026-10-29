'use strict';
const fs=require('fs'),path=require('path');
const here=__dirname;
const raw=fs.readFileSync.bind(fs), open=fs.openSync.bind(fs), stream=fs.createReadStream.bind(fs);
const dep=JSON.parse(raw(path.join(here,'DEPENDENCIES.json'),'utf8'));
const allowed=new Set(dep.entries.flatMap(x=>[path.resolve(x.path),path.resolve(x.path.replace('/NoitaEyePuzzle-lane8/','/NoitaEyePuzzle/'))]));
for(const f of ['DEPENDENCIES.json','BOOKS.json','factory.cjs','guard.cjs']) allowed.add(path.join(here,f));
function check(p){if(typeof p==='number')return;let q=path.resolve(String(p));if(!allowed.has(q))throw Error('unlisted read rejected: '+q);}
fs.readFileSync=function(p,...args){check(p);return raw(p,...args)};
fs.openSync=function(p,flags,...args){if(typeof flags==='string' && !flags.startsWith('r')) throw Error('write forbidden');check(p);return open(p,flags,...args)};
fs.createReadStream=function(p,...args){check(p);return stream(p,...args)};
