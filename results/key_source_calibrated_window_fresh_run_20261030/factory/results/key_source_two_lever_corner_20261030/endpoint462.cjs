'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),root=path.resolve(__dirname,'../..');
const original=fs.readFileSync,seen=new Set(),manifest=JSON.parse(original(__dirname+'/INPUTS.json'));
const allow=new Set(manifest.paths.map(x=>x.path));
for(const x of manifest.paths){const b=original(x.path);if(b.length!==x.bytes||crypto.createHash('sha256').update(b).digest('hex')!==x.sha256)throw Error('pin '+x.path);}
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!s.startsWith(__dirname+'/')&&!allow.has(s))throw Error('outside exact allowlist '+s);seen.add(s);}return original.call(this,p,...args);};
const E=require('./encoders.cjs'),SOURCE=require('./source.cjs'),TC=require('../marathon22_s2_late_returns_20261030/tc109.cjs'),BASE=require('../marathon18_late_resync_20261029/encoders.cjs'),D=require(root+'/scripts/marathon8b_detector_20261029.cjs'),R=require(root+'/scripts/related_text_models_20261025.cjs'),BOOKS=require(root+'/scripts/repetition_structure_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),ids=n=>Array.from({length:n},(_,i)=>i),OPEN=[24,24,24,5,9,5,20,20,20];
function hist(s,A){const a=Array(A).fill(0);for(const x of s)a[x]++;return a;}
const pair=ids(9).map(()=>Array(9).fill(999));let pi=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[pi++];
const models=new Map();
function model(book,k){const tag=book.book+':'+k;if(models.has(tag))return models.get(tag);const m=new Map(),A=book.alphabet.length,seq=Array.from(book.text,c=>book.alphabet.indexOf(c));for(let t=k;t<seq.length;t++){const key=seq.slice(t-k,t).join(','),row=m.get(key)||Array(A).fill(0);row[seq[t]]++;m.set(key,row);}models.set(tag,m);return m;}
function weighted(options,weights,r){let n=weights.reduce((s,x)=>s+x,0),x=(r.below(1e9)+.5)/1e9*n;for(let j=0;j<options.length;j++){x-=weights[j];if(x<=0)return options[j];}return options.at(-1);}
function surrogate(base,arm,trial){
 if(arm==='NAT')return {pt:base.pt.map(s=>s.slice()),attempts:1,gap:null};
 const A=base.alphabet.length,r=E.rng('source',trial,arm),book=BOOKS.load()[trial%9],late=['LATE','AIM','PLANT'].includes(arm),gap=arm==='LATE'?9+r.below(8):arm==='AIM'?9:arm==='PLANT'?24:0;
 const frozen=base.pt.map((s,i)=>s.map((_,t)=>!late&&t<=OPEN[i]));
 // The same copied-book motif locations and literal motif tokens are protected.
 for(const e of base.baseline_events||base.events||[])if(!late||e.at>24+gap)for(let t=e.at;t<e.at+e.tokens.length;t++)frozen[e.body][t]=true;
 const k=arm.startsWith('M')?+arm.slice(1):0,mm=k?model(book,k):null;
 for(let attempt=1;attempt<=1024;attempt++){
  const pt=base.pt.map((s,i)=>s.map((v,t)=>frozen[i][t]?v:null)),bags=base.pt.map(s=>hist(s,A));
  for(let i=0;i<9;i++)for(let t=0;t<pt[i].length;t++)if(pt[i][t]!==null)bags[i][pt[i][t]]--;
  let good=true;
  for(let t=0;t<Math.max(...R.LENGTHS)&&good;t++){
   const groups=[],done=new Set();for(let i=0;i<9;i++)if(t<pt[i].length&&!done.has(i)){const g=ids(9).filter(j=>t<pt[j].length&&(j===i||pair[i][j]>t));g.forEach(j=>done.add(j));groups.push(g);}
   // Larger common-prefix groups first; source constraints only, no key/output use.
   groups.sort((a,b)=>b.length-a.length||a[0]-b[0]);
   for(const g of groups){
    const fixed=g.map(i=>pt[i][t]).filter(x=>x!==null);if(new Set(fixed).size>1){good=false;break;}
    const need=g.filter(i=>pt[i][t]===null),options=ids(A).filter(a=>need.every(i=>bags[i][a]>0)&&(!fixed.length||a===fixed[0])&&ids(9).every(j=>pt[j][t]===null||g.includes(j)||g.every(i=>!(pair[i][j]===t||late&&pair[i][j]<t&&t<=pair[i][j]+gap))||pt[j][t]!==a));
    if(!options.length){good=false;break;}
    const weights=options.map(a=>{
     let w=need.reduce((v,i)=>v*bags[i][a],1);
     if(mm)for(const i of need){const row=mm.get(pt[i].slice(Math.max(0,t-k),t).join(','));w*=((row?.[a]||0)+.25);}
     if(late){const prefer=g.every(i=>base.pt[i][t]===a);w*=prefer?(t>24+gap?1e9:40):1;}
     if(arm==='REFRAIN'){
      // Formulaic 20-character refrain, with frequency-conditioned variable fillers.
      const target=base.pt[0][25+(t%20)];w*=a===target?80:1;
     }
     return Math.max(1e-100,w);
    });
    const a=weighted(options,weights,r);for(const i of need){pt[i][t]=a;bags[i][a]--;}
   }
  }
  if(!good)continue;
  R.eq(pt.map(s=>hist(s,A)),base.pt.map(s=>hist(s,A)));R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(z=>R.lcp(s,z))),R.PREFIX);
  if(late)for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)for(let L=1;L<=gap;L++)R.assert(pt[i][pair[i][j]+L]!==pt[j][pair[i][j]+L],'late gap');
  return {pt,attempts:attempt,gap};
 }
 throw Error('source-only feasibility cap '+arm+' trial '+trial);
}
function qprofile(pt,r=3){const starts=Array(64).fill(0),occupancy=Array(64).fill(0),runs=[],n=36;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){const d=R.lcp(pt[i],pt[j]);let L=1;while(d+L<Math.min(pt[i].length,pt[j].length)){if(pt[i][d+L]!==pt[j][d+L]){L++;continue;}const at=L;while(d+L<Math.min(pt[i].length,pt[j].length)&&pt[i][d+L]===pt[j][d+L])L++;const len=L-at;runs.push({i,j,start:at,length:len});if(len>=r&&at<=64)starts[at-1]++;for(let h=at;h<L&&h<=64;h++)occupancy[h-1]++;}}return {r,starts,rate:starts.map(x=>x/n),occupancy,runs};}
// Nested exact-bag source edit path; no key or ciphertext in dose construction.
function dosed(base,endpoint,arm,trial,d){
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
 R.eq(work,target);const take=d===1?events.length:Math.floor(d*events.length),pt=base.pt.map(s=>s.slice()),touched=pt.map(()=>new Set());
 for(const bundle of events.slice(0,take))for(const [i,t,u]of bundle){[pt[i][t],pt[i][u]]=[pt[i][u],pt[i][t]];touched[i].add(t);touched[i].add(u);}
 R.eq(pt.map(s=>hist(s,base.alphabet.length)),base.pt.map(s=>hist(s,base.alphabet.length)));
 R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 if(d===0)R.eq(pt,base.pt);if(d===1)R.eq(pt,target);
 return {...endpoint,pt,dose_receipt:{rule:'fraction of nested exact-bag tree-preserving edit bundles',bundles:events.length,applied:take,prefix_bundle_swaps:prefix.length,touched:touched.map(x=>x.size),d}};
}
function firstReturns(S){
 const events=Array(64).fill(0),risk=Array(64).fill(0);
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  const d=R.lcp(S[i],S[j]);if(d<=0||d>=Math.min(S[i].length,S[j].length))continue;
  for(let L=1;L<=64&&d+L<Math.min(S[i].length,S[j].length);L++){risk[L-1]++;if(S[i][d+L]===S[j][d+L]){events[L-1]++;break;}}
 }return {events,risk};
}
function main(){const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let trial=null,base,key;
for(const q of jobs){if(Date.now()/1000>=+deadline)throw Error('deadline');if(q.trial!==trial){base=SOURCE.editedSource({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386});const k16=TC.makeKey({m:16,level:3,trial:q.trial,c:.015673386},base.alphabet.length);key=E.key('K0',BASE.key('RA12',k16,q.trial),q.trial);trial=q.trial;}
 const endpoint=surrogate(base,q.id==='PLANT_FULL'?'PLANT':q.id,q.trial),a=dosed(base,endpoint,q.id,q.trial,q.dose??1),S=a.pt.map(p=>E.codec(key,p).out);R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 for(let i=0;i<9;i++){R.eq(E.codec(key,S[i],true).out,a.pt[i]);R.assert(S[i].every((x,t)=>!t||x!==S[i][t-1]),'double');}
 const z={...q,control:false,language:q.trial%9<3?'en':'fi',book:base.book,S,pt:a.pt,key,H:D.detect(S).canonical,source_hash:sha(a.pt),base_source_hash:sha(base.pt),histograms:a.pt.map(s=>hist(s,base.alphabet.length)),base_histograms:base.pt.map(s=>hist(s,base.alphabet.length)),key_hash:sha(key),gap:a.gap,dose:q.dose??1,dose_receipt:a.dose_receipt,source_attempts:a.attempts,Q:qprofile(a.pt),first_returns:firstReturns(S)};
 fs.writeSync(fd,JSON.stringify(z)+'\n');const nn=require('./block_null.cjs').draw(z);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',control:true,parent_id:q.id,language:z.language,book:z.book,S:nn.S,H:D.detect(nn.S).canonical,source_hash:z.source_hash,key_hash:z.key_hash,null_receipt:nn.null_receipt})+'\n');process.stderr.write(JSON.stringify({trial:q.trial,arm:q.id,attempts:a.attempts})+'\n');
}
fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');}
module.exports={surrogate,qprofile,dosed,firstReturns};if(require.main===module)main();
