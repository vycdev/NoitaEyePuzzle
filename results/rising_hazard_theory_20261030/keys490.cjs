'use strict';
// Frozen437 WF11 and canonical K0 factories are read-only. No source loading.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),ids=n=>Array.from({length:n},(_,i)=>i);
const WF=require(ROOT+'/results/marathon26_return_timing_20261030/keys437.cjs');
const BASE=require(ROOT+'/results/marathon18_late_resync_20261029/encoders.cjs');
const allowed=new Set([
  'results/marathon26_return_timing_20261030/keys437.cjs',
  'results/marathon26_return_timing_20261030/keys426.cjs',
  'results/marathon26_return_timing_20261030/keys419.cjs',
  'results/marathon26_return_timing_20261030/keys406.cjs',
  'results/marathon18_late_resync_20261029/encoders.cjs']);
function key(family,A,trial){
  const deck=ids(83),read=ids(A).map(a=>2*a),S=ids(83).map(i=>(i+1)%83),regionF=ids(41).map(i=>2*i),regionN=ids(83).filter(i=>!regionF.includes(i));
  let k;
  if(family==='K0')k=BASE.key('RA12',{deck,read,S,regionF,regionN},trial);
  else if(family==='WF11')k=WF.make('WF11',A,trial);
  else if(family==='COR38'){
    const T=ids(A).map(a=>{let p=ids(83);for(let rail=0;rail<2;rail++)for(let j=0;j<38;j++)p[2*j+rail]=2*((j+a)%38)+rail;return p;});
    k={deck,read,S,actions:T.map(p=>p.map(i=>S[i])),params:{active_width_per_rail:38,fixed_corridor:[76,77,78,79,80,81,82],exponents:ids(A)}};
  }else throw Error(family);
  for(let a=0;a<A;a++)for(let b=0;b<A;b++)if(k.actions[a][k.read[b]]===k.read[a])throw Error('universal no-double');
  return {...k,family,id:'K0',H:0,trial};
}
function main(){let keys=[];for(const [language,A,t]of [['en',27,490100000],['fi',30,490100001]])for(const family of ['K0','WF11','COR38'])keys.push({language,A,...key(family,A,t)});
  let inputs=[...allowed].map(p=>{let b=fs.readFileSync(ROOT+'/'+p);return {path:p,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};});
  fs.writeFileSync(process.argv[2],JSON.stringify({keys,inputs})+'\n');
}
module.exports={key};if(require.main===module)main();
