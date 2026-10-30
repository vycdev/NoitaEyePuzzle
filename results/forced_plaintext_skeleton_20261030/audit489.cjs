'use strict';
// Saved synthetic packets only; no new plants and no target access.
const fs=require('fs'),path=require('path'),readline=require('readline');
const ROOT=path.resolve(__dirname,'../..'),C=require('./detector.cjs'),I=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
async function main(){let packets=0,passages=0;for(const name of ['calibration','pilot1','pilot2']){
 const file=__dirname+'/generated/'+name+'/packets.jsonl';
 for await(const line of readline.createInterface({input:fs.createReadStream(file),crlfDelay:Infinity})){
  if(!line)continue;const q=JSON.parse(line),a=C.detect(q.S).H,b=I.detect(q.S).canonical;
  if(JSON.stringify(a)!==JSON.stringify(q.H)||JSON.stringify(a)!==JSON.stringify(b))throw Error('detector replay '+q.trial);
  if(JSON.stringify(q.S.map(s=>s.length))!==JSON.stringify(R.LENGTHS))throw Error('lengths');
  const tree=q.S.flatMap((s,i)=>q.S.slice(i+1).map(t=>R.lcp(s,t)));
  if(JSON.stringify(tree)!==JSON.stringify(R.PREFIX))throw Error('tree');
  for(const h of a){
   const x=q.S[h.i].slice(h.start,h.end),y=q.S[h.j].slice(h.other_start,h.other_end);
   for(let j=0;j<x.length;j++)for(let i=0;i<j;i++)if((x[i]===x[j])!==(y[i]===y[j]))throw Error('kernel');
  }
  packets++;passages+=a.length;
 }
}fs.writeFileSync(__dirname+'/DETECTOR_AUDIT.json',JSON.stringify({packets,passages,canonical_saved_matches:true,historical_independent_matches:true,pairwise_kernel_witnesses:true,new_plants:0,Eye_reads:0},null,2)+'\n');}
main().catch(e=>{process.stderr.write(e.stack+'\n');process.exitCode=1;});
