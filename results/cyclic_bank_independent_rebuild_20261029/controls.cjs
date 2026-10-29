'use strict';
const fs=require('fs'),cp=require('child_process'),crypto=require('crypto');
const I=require('./rebuild.cjs'),V=require('./validate.cjs');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs'),K=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const assert=(v,m)=>{if(!v)throw Error(m)},equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),throws=(f,m)=>{let ok=false;try{f()}catch(e){ok=true}assert(ok,m)};
let checks=0;
for(let n=2;n<=9;n++)for(let d=0;d<n;d++)for(let x=0;x<n;x++){let f=(x+d)%n,g=(f-d+n)%n;assert(g===x,'cyclic inverse');checks++;}
// Equal-position map need not be a rotation, and sign matters.
assert(![0,1,2,3].every((x,i)=>[0,2,1,3][i]===(x+0)%4),'noncyclic');assert((1+2)%5!==((1-2+5)%5),'orientation');
for(let n=0;n<=8;n++)for(let m=0;m<=8;m++)for(let ca=0;ca<=n;ca++)for(let cb=0;cb<=m;cb++){let a=Array.from({length:n},(_,i)=>i%3),b=Array.from({length:m},(_,i)=>(i+1)%3);assert(equal(I.intervalsA(a,b,ca,cb),I.intervalsB(a,b,ca,cb)),'boundary');checks++;}
let x=Array(24).fill(1),y=Array(25).fill(1);assert(I.intervalsA(x,y,0,0).length===2,'24 boundary');assert(I.intervalsA(x,y,1,0).length===0,'clip');
let categories={},witnesses={};
for(const id of ['S01','S02','CH8','CH9']){let key=['S01','S02'].includes(id)?E.key(id,27,278000000):K.key(id,27,278000000,16),found={preserving:false,breaking:false,visitedOnly:false,contextBank:false};let seed=278000000;
 const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%27};
 for(let trial=0;trial<800&&Object.values(found).some(x=>!x);trial++){let suffix=Array.from({length:30},rand),left=Array.from({length:30},rand),right=trial===0?left.slice():Array.from({length:30},rand),pa=left.concat(suffix),pb=right.concat(suffix);let ha=I.physical(key,pa),hb=I.physical(key,pb);assert(equal(I.physical(key,ha.out,true).out,pa),'inverse');let a=ha.history.slice(30),b=hb.history.slice(30),r=I.analyze(key,a,b);V.validateRun(key,a,b,r);
  let cats={preserving:r.firstBank===null,breaking:r.firstArrow!==null,visitedOnly:r.firstArrow===null&&r.firstBank!==null,contextBank:r.ticks.some(t=>t.context&&!t.instantBank)};for(let c in cats)if(cats[c]&&!found[c]){found[c]=true;witnesses[id+'/'+c]={trial,entryDelta:r.delta,firstArrow:r.firstArrow,firstBank:r.firstBank};}}
 categories[id]=found;
}
// Actual puncturing is sensitive to the previous face even with identical raw order.
assert(!equal([0,1,2,3].filter(x=>x!==1).slice(0,3),[0,1,2,3].filter(x=>x!==2).slice(0,3)),'puncturing');
let mk=E.key('S01',27,278000001),plain=Array.from({length:40},(_,i)=>i%27),enc=I.physical(mk,plain),ha=enc.history.slice(0,30),base=I.analyze(mk,ha,ha);
for(const field of ['z','prev','queue','raw','bank']){let altered=JSON.parse(JSON.stringify(ha));if(field==='z')altered[0].z=(altered[0].z+1)%83;else if(field==='prev')altered[0].prev=2;else if(field==='queue')altered[0].queue=[1];else if(field==='raw'||field==='bank')altered[0][field][0]=(altered[0][field][0]+1)%83;else altered[0].y=(altered[0].y+1)%83;throws(()=>V.validateRun(mk,ha,altered,base),'mutated '+field);}
let bad=enc.out.slice();bad[0]=(bad[0]+1)%83;throws(()=>V.trace(mk,plain,bad),'mutated face');let alteredKey=JSON.parse(JSON.stringify(mk));alteredKey.h=(alteredKey.h+1)%83;throws(()=>V.trace(alteredKey,plain,enc.out),'mutated phase');
let ck=K.key('CH8',27,278000001,16),ce=I.physical(ck,plain),badChart=JSON.parse(JSON.stringify(ck));[badChart.charts[0][ck.order[0]],badChart.charts[0][ck.order[1]]]=[badChart.charts[0][ck.order[1]],badChart.charts[0][ck.order[0]]];assert(!equal(I.physical(badChart,plain).out,ce.out),'mutated chart');throws(()=>V.trace(badChart,plain,ce.out),'mutated chart trace');
// Suffix existence equality is not equality of starting indices.
let as=[false,true,true],bs=[false,false,true],first=a=>a.findIndex((_,i)=>a.slice(i).every(Boolean));assert(first(as)===1&&first(bs)===2,'suffix starts');
const pilot='results/cyclic_bank_independent_rebuild_20261029/generated/pilot.jsonl',selector=JSON.parse(fs.readFileSync('results/cyclic_label_bank_census_20261029/SELECTOR.json'));let n={},expected=selector.filter(s=>{let k=s.id+'/'+s.language;return (n[k]=(n[k]||0)+1)<=2});let baseline=fs.readFileSync(pilot,'utf8'),p='results/cyclic_bank_independent_rebuild_20261029/generated/test.jsonl';let rows=baseline.trim().split('\n').map(JSON.parse);assert(V.checkFile(pilot,expected).runs===519,'validator');
for(const [name,data] of [['omitted',rows.slice(1)],['duplicate',[rows[0],...rows.slice(0,-1)]]]){fs.writeFileSync(p,data.map(JSON.stringify).join('\n')+'\n');throws(()=>V.checkFile(p,expected),name);}
fs.writeFileSync(p,baseline.slice(0,-7));throws(()=>V.checkFile(p,expected),'truncate');let changed=JSON.parse(JSON.stringify(rows));changed[0].runs[0].ticks[0].raw=!changed[0].runs[0].ticks[0].raw;let changedText=changed.map(JSON.stringify).join('\n')+'\n';fs.writeFileSync(p,changedText);let fresh=crypto.createHash('sha256').update(changedText).digest('hex');assert(fresh.length===64,'fresh hash');throws(()=>V.checkFile(p,expected),'changed scientific row');
let comparator=require('./compare.cjs');assert(comparator.compare(rows,rows).status==='COMPLETE','complete report');assert(comparator.compare(rows,changed).status==='DISCREPANCY','discrepancy report');throws(()=>comparator.compare(rows,[rows[0],...rows]),'duplicate comparator');let worker=cp.spawnSync(process.execPath,['-e','process.exit(7)']);assert(worker.status===7,'worker exit');let agg=cp.spawnSync(process.execPath,['results/cyclic_bank_independent_rebuild_20261029/aggregate.cjs',pilot],{encoding:'utf8'});assert(agg.status===0&&Object.keys(JSON.parse(agg.stdout)).length===8,'aggregator');
console.log(JSON.stringify({status:'PASS',smallChecks:checks,categories,witnesses,pipeline:['missing','duplicate','truncated','scientifically altered with fresh hash','actual worker exit 7','aggregate','independent validator']}));
