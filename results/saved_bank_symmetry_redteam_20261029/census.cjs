'use strict';
// Step 232 exposed replication; no step 216 tracer/prediction code is imported.
const fs=require('fs'),crypto=require('crypto'),{trace,sha}=require('./replay.cjs');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs');
const H=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const root='results/saved_bank_symmetry_redteam_20261029/', mod=x=>(x%83+83)%83;
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),digest=b=>crypto.createHash('sha256').update(b).digest('hex');
function secondary(k,plain){
 let history=[],prev=-1,h=k.h,token=0,q=[],result=[];
 const inversePriority={};if(k.P)for(let i=0;i<83;i++)inversePriority[k.P[i]]=i;
 for(let t=0;t<plain.length;t++){
  const last=history.length?history[history.length-1]:0, second=history.length>1?history[history.length-2]:0;
  let locked=0;for(const r of q)if(r>=0){locked|=1<<r;locked|=1<<((r+1)%8);locked|=1<<((r+7)%8)}
  let coords=[];
  if(k.id==='S01'){
   for(let group=0;group<2;group++)for(const x of k.P)if(Number((locked>>>(x%8))&1)===group)coords.push(x);
  }else if(k.id==='S02'){for(let i=0;i<83;i++)coords.push(mod(token+i));}
  else {for(const x of k.order)coords.push(k.id==='CH8'?k.charts[last][x]:x)}
  const shift=mod(h+(k.id==='CH9'?7*last+11*second:0));
  const raw=coords.map(c=>k.L[mod(c+shift)]), bank=[];
  for(const x of raw)if(x!==prev&&bank.length<k.A)bank.push(x);
  const a=plain[t],y=bank[a];result.push({raw,bank,prev,h,queue:q.slice(),locks:locked,token,last,second,a,y});
  if(k.id==='S01'){q=q.concat([(locked&(1<<(a%8)))?-1:a%8]);if(q.length>3)q=q.slice(-3)}
  if(k.id==='S02')token=mod(token+(a===k.A-1?-(a+1):a+1));
  h=mod(h+(k.step||k.weights)[a]);prev=y;history.push(a);
 }
 return result;
}
function enumerate(a,b,ca,cb){let out=[];for(let d=1-a.length;d<b.length;d++){
 const lo=Math.max(0,-d,ca,cb-d),hi=Math.min(a.length,b.length-d);let start=null;
 for(let i=lo;i<=hi;i++){let yes=i<hi&&a[i]===b[i+d];if(yes&&start===null)start=i;if(!yes&&start!==null){if(i-start>=24)out.push([d,start,i-start]);start=null}}
 }return out;}
function enumerate2(a,b,ca,cb){let out=[];for(let i=ca;i<a.length;i++)for(let j=cb;j<b.length;j++){
 if(a[i]!==b[j]||(i>ca&&j>cb&&a[i-1]===b[j-1]))continue;
 let n=0;while(i+n<a.length&&j+n<b.length&&a[i+n]===b[j+n])n++;
 if(n>=24)out.push([j-i,i,n]);
 }return out.sort((x,y)=>x[0]-y[0]||x[1]-y[1]);}
function cyclic(a,b){let m=Array(83);for(let i=0;i<83;i++)m[a[i]]=b[i];return m;}
function bankOK(a,b,m){return a.bank.every((v,i)=>m[v]===b.bank[i]);}
function rawOK(a,b,m){return a.raw.every((v,i)=>m[v]===b.raw[i]);}
function context(a,b,id){if(id==='S01')return a.locks===b.locks;if(id==='S02')return mod(a.token+a.h)===mod(b.token+b.h);if(id==='CH8')return a.last===b.last;return a.last===b.last&&a.second===b.second;}
function streaming(xs,ys){let f={},r={};for(let i=0;i<xs.length;i++){let x=xs[i],y=ys[i];if((x in f&&f[x]!==y)||(y in r&&r[y]!==x))return {at:i,arrow:[x,y],priorForward:f[x]??null,priorReverse:r[y]??null};f[x]=y;r[y]=x}return null}
function kernel(xs,ys){for(let i=0;i<xs.length;i++)for(let j=0;j<i;j++)if((xs[i]===xs[j])!==(ys[i]===ys[j]))return i;return null}
function run(a,b,id){const m=cyclic(a[0].raw,b[0].raw);let flags=[],bankFailure=null,rawFailure=null;
 for(let i=0;i<a.length;i++){
  const v={bank:bankOK(a[i],b[i],m),raw:rawOK(a[i],b[i],m),context:context(a[i],b[i],id),omission:m[a[i].prev]===b[i].prev};
  // Independent all-letter computation from face-index inverse (instead of bankOK).
  const pos=Array(83);for(let z=0;z<83;z++)pos[a[0].raw[z]]=z;
  const check=a[i].bank.every((x,j)=>b[0].raw[pos[x]]===b[i].bank[j]);if(check!==v.bank)throw Error('bank formula mismatch at '+i);
  if(!v.bank&&bankFailure===null)bankFailure=i;if(!v.raw&&rawFailure===null)rawFailure=i;flags.push(v);
 }
 const x=a.map(s=>s.y),y=b.map(s=>s.y),conf=streaming(x,y);if((conf?.at??null)!==kernel(x,y))throw Error('kernel mismatch');
 let suffix=null;for(let i=0;i<a.length;i++){let nm=cyclic(a[i].raw,b[i].raw),pass=true;for(let j=i;j<a.length;j++)if(!bankOK(a[j],b[j],nm)){pass=false;break}if(pass){suffix=i;break}}
 let contextRaw=null;for(let i=0;i<flags.length;i++)if(flags.slice(i).every(v=>v.context&&v.raw)){contextRaw=i;break}
 return {length:a.length,first_arrow_conflict:conf,first_bank_failure:bankFailure,first_raw_failure:rawFailure,original_bank_whole:bankFailure===null,visited_whole:conf===null,visited_only:conf===null&&bankFailure!==null,context_without_bank:flags.some(v=>v.context&&!v.bank),omission_obstruction:flags.some(v=>v.raw&&!v.omission),context_raw_suffix:contextRaw,new_map_suffix:suffix,censored:suffix===null,ticks:flags};
}
function packets(){let sel=JSON.parse(fs.readFileSync('results/saved_bank_symmetry_census_20261029/SELECTOR.json'));
 let pins=JSON.parse(fs.readFileSync('results/saved_bank_symmetry_census_20261029/INPUTS.json'));let all=pins.map(p=>{let bytes=fs.readFileSync(p.path);if(bytes.length!==p.bytes||digest(bytes)!==p.sha256)throw Error('pin mismatch '+p.path);return bytes.toString().trim().split('\n').map(JSON.parse)});
 return sel.map(x=>{let group=x.id.startsWith('S')?0:x.stage==='main'?1:2;let found=all[group].filter(p=>p.id===x.id&&p.trial===x.trial&&p.language===x.language);if(found.length!==1)throw Error('selector');let p=found[0];let k=x.id.startsWith('S')?E.key(x.id,x.language==='en'?27:30,x.trial):H.key(x.id,x.language==='en'?27:30,x.trial,0);if(sha(k)!==x.key_hash)throw Error('key');let pt=p.S.map(s=>trace(k,s).out);if(sha(pt)!==x.source_hash)throw Error('source');return {x,p,k,pt};});}
function packetRows(z){let states=z.pt.map((p,i)=>{let s=trace(z.k,z.p.S[i]).states,t=secondary(z.k,p);if(!equal(s,t))throw Error('secondary state '+JSON.stringify(z.x)+' body '+i);if(!equal(trace(z.k,p,false).out,z.p.S[i]))throw Error('physical');return s});
 let cuts=z.pt.map((p,i)=>Math.max(...z.pt.map((q,j)=>{if(i===j)return 0;let n=0;while(n<p.length&&n<q.length&&p[n]===q[n])n++;return n})));let rows=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let runs=enumerate(z.pt[i],z.pt[j],cuts[i],cuts[j]);if(!equal(runs,enumerate2(z.pt[i],z.pt[j],cuts[i],cuts[j])))throw Error('enumerator mismatch');
  for(const [d,s,n] of runs){let a=states[i].slice(s,s+n),b=states[j].slice(s+d,s+d+n);rows.push({id:z.x.id,language:z.x.language,trial:z.x.trial,stage:z.x.stage,pair:[i,j],offset:d,start:s,length:n,cuts:[cuts[i],cuts[j]],...run(a,b,z.x.id)});}
 }return {rows,characters:z.pt.reduce((n,p)=>n+p.length,0)};}
module.exports={secondary,enumerate,enumerate2,cyclic,bankOK,rawOK,context,streaming,kernel,run,packets,packetRows,equal,digest,root};
