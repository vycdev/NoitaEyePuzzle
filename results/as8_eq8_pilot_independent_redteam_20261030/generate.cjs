'use strict';
// All input laws are pinned shared dependencies. No producer-386 mechanism import.
const fs=require('fs'),path=require('path'),assert=require('assert');
const root=path.resolve(__dirname,'../..');
// Enforce the declared static closure, and record every JS module and explicit read.
const closure=JSON.parse(fs.readFileSync(root+'/results/marathon23_late_returns_no_reader_20261030/INPUT_CLOSURE.json'));
const allowed=new Set(closure.files.map(x=>x.path.replace('/Users/vycdev/code/NoitaEyePuzzle-lane2/',root+'/')));
const seen=new Set(),Module=require('module'),load=Module._load,originalRead=fs.readFileSync;
function permit(p){return p.startsWith(__dirname+'/')||allowed.has(p);}
Module._load=function(request,parent,isMain){const p=Module._resolveFilename(request,parent,isMain);if(path.isAbsolute(p)){if(!permit(p))throw Error('outside allowed module closure '+p);seen.add(p);}return load.apply(this,arguments);};
fs.readFileSync=function(p,...args){if(typeof p==='string'){p=path.resolve(p);if(!permit(p))throw Error('outside allowed read closure '+p);seen.add(p);}return originalRead.call(this,p,...args);};
const src=require(root+'/results/marathon22_s2_late_returns_20261030/source.cjs');
const core=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs');
const detector=require(root+'/scripts/marathon8b_detector_20261029.cjs');
const {pull,inverse}=require('./physics.cjs'),nul=require('./null.cjs'),{sequence,vectors}=require('./count_control.cjs'),{support}=require('./support.cjs');
const arms=['K0','LF4','AS8','EQ8'];
function produce(trial){
 let p=src.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:8,level:3,c:.015673386});
 let k=core.key('RA12',p.key,trial),out=[];
 for(const id of arms){let S=[],traces=[];for(const pt of p.pt){let a=pull(k,id,pt),b=inverse(k,id,pt);assert.deepStrictEqual(a,b);assert.deepStrictEqual(pull(k,id,a.outputs,true).outputs,pt);assert.deepStrictEqual(inverse(k,id,a.outputs,true).outputs,pt);S.push(a.outputs);traces.push(a.trace);}
  let H=detector.detect(S).canonical,orig={id,trial,pt:p.pt,key:k,S,H,source_hash:p.source_hash,book:p.book,language:p.language};
  let N=nul.draw(orig),NH=detector.detect(N.S).canonical;
  for(const [kind,s,h,receipt] of [['original',S,H,null],['null',N.S,NH,N.null_receipt]]){let c=sequence(s),v=vectors(s);assert.deepStrictEqual(c.hits,v.hits);assert.deepStrictEqual(c.opp,v.opp);out.push({id,kind,trial,pt:p.pt,key:k,S:s,H:h,source_hash:p.source_hash,book:p.book,language:p.language,trace:kind==='original'?traces:null,receipt,returns:c,support:support(s,h)});}
 }
 return out;
}
const [dest,...ids]=process.argv.slice(2);if(!dest||!ids.length)throw Error('destination and IDs required');let rows=[];for(const n of ids){const t=Date.now();rows.push(...produce(Number(n)));process.stderr.write(JSON.stringify({trial:n,seconds:(Date.now()-t)/1000,rows:rows.length})+'\n');}fs.writeFileSync(dest,JSON.stringify(rows)+'\n',{flag:'wx'});fs.writeFileSync(dest+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n',{flag:'wx'});
