'use strict';
const fs=require('fs'),crypto=require('crypto'), path=require('path');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs');
const H=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const replay=require('./replay.cjs'), independent=require('./independent.cjs');
const dir=__dirname, mod=x=>(x%83+83)%83, same=(a,b)=>JSON.stringify(a)===JSON.stringify(b), hash=x=>crypto.createHash('sha256').update(x).digest('hex');
function assert(c,s){if(!c)throw Error(s)}
function phase(k,s){return mod(s.h+(k.id==='S02'?s.token:k.id==='CH9'?7*s.last+11*s.second:0))}
// Independent encoder/decoder: queue-derived lock groups and explicit bank construction.
function trace(k,values,decode){let h=k.h,token=0,prev=-1,q=[],history=[],out=[],states=[];
 for(const value of values){let last=history.at(-1)??0,second=history.at(-2)??0,locks=0;
  for(const v of q)if(v>=0)for(const r of [v,(v+1)%8,(v+7)%8])locks|=1<<r;
  let ord=[];if(k.id==='S01'){for(let g=0;g<2;g++)for(const v of k.P)if(Number(!!(locks&(1<<(v%8))))===g)ord.push(v)}
  else if(k.id==='S02')for(let i=0;i<83;i++)ord.push(mod(i+token));
  else for(const v of k.order)ord.push(k.id==='CH8'?k.charts[last][v]:v);
  let shift=mod(h+(k.id==='CH9'?7*last+11*second:0));let raw=ord.map(v=>k.L[mod(v+shift)]),bank=[];
  for(const v of raw)if(v!==prev&&bank.length<k.A)bank.push(v);
  let a=decode?bank.indexOf(value):value;assert(a>=0&&a<k.A,'illegal symbol');let y=bank[a];
  states.push({raw,bank,prev,h,queue:q.slice(),locks,token,last,second,a,y});out.push(decode?a:y);
  if(k.id==='S01'){q.push(locks&(1<<(a%8))?-1:a%8);if(q.length>3)q.shift()}
  if(k.id==='S02')token=mod(token+(a===k.A-1?-1:1)*(a+1));
  h=mod(h+(k.step||k.weights)[a]);prev=y;history.push(a);
 }return {out,states}}
function cuts(pt){return pt.map((a,i)=>Math.max(0,...pt.map((b,j)=>{if(i===j)return 0;let n=0;while(n<a.length&&n<b.length&&a[n]===b[n])n++;return n}))) }
function runs(a,b,ca,cb){let out=[];for(let d=1-a.length;d<b.length;d++){let lo=Math.max(0,-d,ca,cb-d),hi=Math.min(a.length,b.length-d),s=null;for(let i=lo;i<=hi;i++){if(i<hi&&a[i]===b[i+d]){if(s===null)s=i}else if(s!==null){if(i-s>=24)out.push([d,s,i-s]);s=null}}}return out}
function runs2(a,b,ca,cb){let out=[];for(let i=ca;i<a.length;i++)for(let j=cb;j<b.length;j++){if(a[i]!==b[j]||(i>ca&&j>cb&&a[i-1]===b[j-1]))continue;let n=0;while(i+n<a.length&&j+n<b.length&&a[i+n]===b[j+n])n++;if(n>=24)out.push([j-i,i,n])}return out.sort((x,y)=>x[0]-y[0]||x[1]-y[1])}
function context(k,a,b){return k.id==='S01'?same(a.queue,b.queue):k.id==='S02'?true:k.id==='CH8'?a.last===b.last:a.last===b.last&&a.second===b.second}
function predicates(k,a,b,d,independent=false){let inv=[];k.L.forEach((v,i)=>inv[v]=i);let mp=v=>v===-1?-1:k.L[mod(inv[v]+d)];
 let eq=(x,y)=>independent?(x===-1||y===-1?x===y:mod(inv[y]-inv[x])===d):mp(x)===y;
 return {raw:a.raw.every((v,i)=>eq(v,b.raw[i])),omit:eq(a.prev,b.prev),bank:a.bank.length===b.bank.length&&a.bank.every((v,i)=>eq(v,b.bank[i]))}}
function arrow(a,b){let f=new Map(),r=new Map();for(let t=0;t<a.length;t++){let x=a[t],y=b[t];if((f.has(x)&&f.get(x).value!==y)||(r.has(y)&&r.get(y).value!==x))return {at:t,arrow:[x,y],prior_forward:f.get(x)??null,prior_reverse:r.get(y)??null};f.set(x,{value:y,at:t});r.set(y,{value:x,at:t})}return null}
function kernel(a,b){for(let i=0;i<a.length;i++)for(let j=0;j<i;j++)if((a[i]===a[j])!==(b[i]===b[j]))return i;return null}
function suffix(v){for(let i=v.length-1;i>=0;i--)if(!v[i])return i+1<v.length?i+1:null;return v.length?0:null}
function measure(k,a,b,independent=false){let n=a.length,d=mod(phase(k,b[0])-phase(k,a[0]));let ticks=[];
 for(let t=0;t<n;t++){let z=mod(phase(k,b[t])-phase(k,a[t])),fixed=predicates(k,a[t],b[t],d,independent),instant=predicates(k,a[t],b[t],z,independent);ticks.push({delta:z,fixed,instant,context:context(k,a[t],b[t]),token_equal:a[t].token===b[t].token,phase_equal:phase(k,a[t])===phase(k,b[t])})}
 let conf=arrow(a.map(x=>x.y),b.map(x=>x.y));assert((conf?.at??null)===kernel(a.map(x=>x.y),b.map(x=>x.y)),'kernel');
 let first=ticks.findIndex(t=>!t.fixed.bank),newSuffix=null;for(let t=0;t<n;t++){let nd=ticks[t].delta,ok=true;for(let u=t;u<n&&ok;u++)ok=predicates(k,a[u],b[u],nd,independent).bank;if(ok){newSuffix=t;break}}
 return {entry_delta:d,first_arrow_conflict:conf,first_bank_failure:first<0?null:first,whole_visited:conf===null,whole_bank:first<0,visited_only:conf===null&&first>=0,context_without_covariance:ticks.some(t=>t.context&&!t.instant.raw),context_without_bank:ticks.some(t=>t.context&&!t.instant.bank),omission_obstruction:ticks.some(t=>t.context&&t.instant.raw&&!t.instant.omit&&!t.instant.bank),context_suffix:suffix(ticks.map(x=>x.context)),instant_raw_suffix:suffix(ticks.map(x=>x.instant.raw)),new_fixed_bank_suffix:newSuffix,ticks}}
function packets(){let pins=JSON.parse(fs.readFileSync(path.join(dir,'INPUTS.json'))),sel=JSON.parse(fs.readFileSync(path.join(dir,'SELECTOR.json')));let groups=pins.map(x=>{let b=fs.readFileSync(x.path);assert(b.length===x.bytes&&hash(b)===x.sha256,'input hash');return b.toString().trim().split('\n').map(JSON.parse)});assert(sel.length===224,'selector count');return sel.map(x=>{let g=x.id[0]==='S'?0:x.stage==='main'?1:2,found=groups[g].filter(p=>p.id===x.id&&p.language===x.language&&p.trial===x.trial);assert(found.length===1,'identity');let p=found[0],k=x.id[0]==='S'?E.key(x.id,x.language==='en'?27:30,x.trial):H.key(x.id,x.language==='en'?27:30,x.trial,0);assert(hash(JSON.stringify(k))===x.key_hash&&p.key_hash===x.key_hash&&(p.source_sha||p.source_hash)===x.source_hash,'key/record');let pt=p.S.map(s=>trace(k,s,true).out);assert(hash(JSON.stringify(pt))===x.source_hash,'source');return {x,p,k,pt}})}
function packet(z){let states=z.pt.map((p,i)=>{let codec=z.x.id[0]==='S'?E.codec:H.codec;assert(same(codec(z.k,p,false),z.p.S[i])&&same(codec(z.k,z.p.S[i],true),p),'factory physical');let a=trace(z.k,p,false),b=replay.trace(z.k,z.p.S[i],true);assert(same(a.out,z.p.S[i])&&same(b.out,p)&&same(a.states,b.states),'physical/state');return [a.states,b.states]});let c=cuts(z.pt),rows=[];
 for(let i=0;i<z.pt.length;i++)for(let j=i+1;j<z.pt.length;j++){let r=runs(z.pt[i],z.pt[j],c[i],c[j]);assert(same(r,runs2(z.pt[i],z.pt[j],c[i],c[j])),'runs');for(const [d,s,n] of r){let a=states[i][0].slice(s,s+n),b=states[j][0].slice(s+d,s+d+n),aa=states[i][1].slice(s,s+n),bb=states[j][1].slice(s+d,s+d+n);let x=measure(z.k,a,b),y=independent.measure(z.k,aa,bb);assert(same(x,y),'independent measurement');assert((x.first_arrow_conflict?.at??null)===kernel(z.p.S[i].slice(s,s+n),z.p.S[j].slice(s+d,s+d+n)),'cipher kernel');rows.push({pair:[i,j],offset:d,start:s,length:n,cuts:[c[i],c[j]],...x})}}
 return {characters:z.pt.reduce((x,p)=>x+p.length,0),rows}}
module.exports={trace,phase,cuts,runs,runs2,context,predicates,arrow,kernel,suffix,measure,packets,packet,same,hash,assert};
