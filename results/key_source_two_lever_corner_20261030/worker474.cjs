'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..');
// This exact inherited module pins its closure and installs an exact-path read guard.
const P=require('./endpoint462.cjs'),SOURCE=require('./source.cjs'),E=require('./encoders.cjs'),K=require('../structured_key_dose_frontier_20261030/keys419.cjs'),CODEC=require('../structured_key_dose_frontier_20261030/canonical419.cjs'),TC=require('../marathon22_s2_late_returns_20261030/tc109.cjs'),BASE=require('../marathon18_late_resync_20261029/encoders.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),OPEN=[24,24,24,5,9,5,20,20,20],sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function hist(s,A){const h=Array(A).fill(0);for(const a of s)h[a]++;return h;}
function suffixOnly(base,endpoint,arm,trial,d){
 if(!(d>=0&&d<=1))throw Error('dose bounds');
 const target=endpoint.pt,work=base.pt.map(s=>s.slice()),events=[],prefix=[];
 // All prefix/fork donor swaps are one atomic tree-preserving edit bundle.
 for(let i=0;i<9;i++)for(let t=0;t<=OPEN[i];t++)if(work[i][t]!==target[i][t]){
  let u=t+1;while(u<work[i].length&&work[i][u]!==target[i][t])u++;
  if(u===work[i].length)throw Error('prefix donor');
  [work[i][t],work[i][u]]=[work[i][u],work[i][t]];prefix.push([i,t,u]);
 }
 if(prefix.length)events.push(prefix);
 R.eq(work.flatMap((s,i)=>work.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 const rr=E.rng('dose462',trial,arm),orders=work.map((s,i)=>ids(s.length).filter(t=>t>OPEN[i]));
 for(const a of orders)for(let j=a.length-1;j>0;j--){const k=rr.below(j+1);[a[j],a[k]]=[a[k],a[j]];}
 const pending=orders.map((a,i)=>a.filter(t=>work[i][t]!==target[i][t]));
 while(pending.some(a=>a.length)){
  const candidates=ids(9).filter(i=>pending[i].length),i=candidates[rr.below(candidates.length)],t=pending[i].shift();
  if(work[i][t]===target[i][t])continue;
  const u=pending[i].find(u=>work[i][u]!==target[i][u]&&work[i][u]===target[i][t]);if(u===undefined)throw Error('suffix donor');
  [work[i][t],work[i][u]]=[work[i][u],work[i][t]];events.push([[i,t,u]]);
 }
 R.eq(work,target);const suffix=prefix.length?events.slice(1):events;const take=d===1?suffix.length:Math.floor(d*suffix.length),pt=base.pt.map(s=>s.slice()),touched=pt.map(()=>new Set());
 for(const bundle of suffix.slice(0,take))for(const [i,t,u]of bundle){[pt[i][t],pt[i][u]]=[pt[i][u],pt[i][t]];touched[i].add(t);touched[i].add(u);}
 R.eq(pt.map(s=>hist(s,base.alphabet.length)),base.pt.map(s=>hist(s,base.alphabet.length)));
 R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 if(d===0)R.eq(pt,base.pt);
 return {...endpoint,pt,gap:null,dose_receipt:{rule:'exact462 suffix swaps only; atomic prefix bundle omitted',bundles:suffix.length,applied:take,prefix_bundle_swaps:prefix.length,touched:touched.map(x=>x.size),d}};
}
function run(jobs){let prev=null,base,endpoint,plant,core;const out=[];
for(const q of jobs){
 if(Date.now()/1000>=Number(process.env.TASK_DEADLINE))throw Error('deadline');
 if(prev!==q.trial){base=SOURCE.editedSource({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386});endpoint=P.surrogate(base,'LATE',q.trial);plant=null;core=TC.makeKey({m:16,level:3,trial:q.trial,c:.015673386},base.alphabet.length);prev=q.trial;}
 let a;
 if(q.source_path==='NAT')a={pt:base.pt,gap:null,attempts:1};
 else if(q.source_path==='PLANT'){if(!plant)plant=P.surrogate(base,'PLANT',q.trial);a=P.dosed(base,plant,'PLANT',q.trial,q.dose);}
 else if(q.source_path==='FULL')a=P.dosed(base,endpoint,'LATE',q.trial,q.dose);
 else if(q.source_path==='SUF')a=suffixOnly(base,endpoint,'LATE',q.trial,q.dose);
 else throw Error('source path');
 let key=q.key_level==='K0'?E.key('K0',BASE.key('RA12',core,q.trial),q.trial):K.make(q.key_level,base.alphabet.length,q.trial);
 const S=a.pt.map(p=>{const z=CODEC.codec(key,p);R.assert(z.guards===0,'guard');R.eq(CODEC.codec(key,z.out,true).out,p);return z.out;});
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 for(const s of S)R.assert(s.every((x,t)=>!t||x!==s[t-1]),'double');
 if(q.source_path==='SUF')for(let i=0;i<9;i++)R.eq(a.pt[i].slice(0,OPEN[i]+1),base.pt[i].slice(0,OPEN[i]+1));
 const z={...q,control:false,language:q.trial%9<3?'en':'fi',book:base.book,S,pt:a.pt,key,H:D.detect(S).canonical,source_hash:sha(a.pt),base_source_hash:sha(base.pt),histograms:a.pt.map(s=>hist(s,base.alphabet.length)),base_histograms:base.pt.map(s=>hist(s,base.alphabet.length)),key_hash:sha(key),gap:a.gap,dose_receipt:a.dose_receipt,source_attempts:a.attempts,Q:P.qprofile(a.pt),first_returns:P.firstReturns(S)};
 R.eq(z.histograms,z.base_histograms);out.push(z);
 const nn=require('./block_null.cjs').draw(z);out.push({...q,id:q.id+'_NULL',parent_id:q.id,control:true,language:z.language,book:z.book,S:nn.S,H:D.detect(nn.S).canonical,source_hash:z.source_hash,key_hash:z.key_hash,null_receipt:nn.null_receipt});
 process.stderr.write(JSON.stringify({trial:q.trial,id:q.id})+'\n');
}return out;}
if(require.main===module){const [src,dst]=process.argv.slice(2);const out=run(JSON.parse(fs.readFileSync(src)));fs.writeFileSync(dst,out.map(z=>JSON.stringify(z)).join('\n')+'\n',{flag:'wx'});}
module.exports={suffixOnly,run};
