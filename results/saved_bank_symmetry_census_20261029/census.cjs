'use strict';
// Step 216: synthetic supplied-key reconstruction. Never reads target arrays.
const fs=require('fs'), crypto=require('crypto'), path=require('path');
const here=__dirname, gen=path.join(here,'generated');
const enc=require('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/marathon8b_encoders_20261029.cjs');
const ch=require('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon9_20261029/marathon9_worker.cjs');
const sha=x=>crypto.createHash('sha256').update(typeof x==='string'?x:JSON.stringify(x)).digest('hex');
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b), mod=x=>(x%83+83)%83;
const assert=(v,s)=>{if(!v)throw Error(s)};
function key(p){let k=p.id[0]==='S'?enc.key(p.id,p.language==='en'?27:30,p.trial):ch.key(p.id,p.language==='en'?27:30,p.trial,0);assert(sha(k)===p.key_hash,'key hash '+p.id+' '+p.trial);return k;}
function trace(k,input,decode=false){
 let h=k.h,token=0,prev=-1,last=0,second=0,q=[],locks=0,records=[],out=[];
 const pr=[];if(k.P)k.P.forEach((x,i)=>pr[x]=i);
 for(const v of input){
  let ord=Array.from({length:83},(_,i)=>i), z=h;
  if(k.id==='S01')ord.sort((a,b)=>Number(!!(locks&(1<<(a%8))))-Number(!!(locks&(1<<(b%8))))||pr[a]-pr[b]);
  if(k.id==='S02'){z=mod(h+token);ord=ord.map(x=>mod(x+token));}
  if(k.id==='CH8')ord=k.order.map(x=>k.charts[last][x]);
  if(k.id==='CH9'){ord=k.order.slice();z=mod(h+7*last+11*second);}
  const raw=ord.map(x=>k.L[mod(x+(k.id==='CH9'?z:h))]);
  const bank=raw.filter(x=>x!==prev).slice(0,k.A);const a=decode?bank.indexOf(v):v;
  assert(a>=0&&a<k.A,'illegal bank');const y=bank[a];
  let rec={h,z,token,prev,last,second,q:q.slice(),locks,ord,raw,bank,a,y};out.push(decode?a:y);
  if(k.id==='S01') {const r=a%8;q.push(locks&(1<<r)?-1:r);if(q.length>3)q.shift();locks=0;for(const x of q)if(x>=0)for(const t of [x,(x+1)%8,(x+7)%8])locks|=1<<t;}
  if(k.id==='S02')token=mod(token+(a===k.A-1?-1:1)*(1+a));
  h=mod(h+(k.step||k.weights)[a]);second=last;last=a;prev=y;
  rec.next={h,token,prev,last,second,q:q.slice(),locks};records.push(rec);
 }return {out,records};
}
function independentKernel(a,b){for(let i=0;i<a.length;i++)for(let j=0;j<i;j++)if((a[i]===a[j])!==(b[i]===b[j]))return [i,j];return [a.length,null];}
function arrows(a,b){const f=new Map(),r=new Map();for(let i=0;i<a.length;i++){let x=a[i],y=b[i];if((f.has(x)&&f.get(x)!==y)||(r.has(y)&&r.get(y)!==x))return i;f.set(x,y);r.set(y,x);}return a.length;}
function eligible(p){let cuts=p.map((a,i)=>Math.max(...p.map((b,j)=>{if(i===j)return 0;let x=0;while(x<Math.min(a.length,b.length)&&a[x]===b[x])x++;return x;})));let runs=[];
 for(let i=0;i<p.length;i++)for(let j=i+1;j<p.length;j++)for(let d=-(p[i].length-1);d<p[j].length;d++){
  let x=Math.max(cuts[i],cuts[j]-d,0), end=Math.min(p[i].length,p[j].length-d),start=-1;
  for(;x<=end;x++){let yes=x<end&&p[i][x]===p[j][x+d];if(yes&&start<0)start=x;if(!yes&&start>=0){if(x-start>=24)runs.push([i,j,start,start+d,x-start]);start=-1;}}
 }return runs;}
function audit(k,a,b){const inv=[];k.L.forEach((v,i)=>inv[v]=i);let delta=mod(b.z-a.z);const map=x=>x<0?-1:k.L[mod(inv[x]+delta)];let raw=a.raw.every((x,i)=>map(x)===b.raw[i]);let omit=map(a.prev)===b.prev;let bank=a.bank.every((x,i)=>map(x)===b.bank[i]);return {delta,raw,omit,bank,context:k.id==='S01'?eq(a.q,b.q):k.id==='S02'?true:k.id==='CH8'?a.last===b.last:(a.last===b.last&&a.second===b.second)};}
function select(){const ins=JSON.parse(fs.readFileSync(path.join(here,'INPUTS.json')));let all=[];for(let idx=0;idx<ins.length;idx++){
 const p=fs.readFileSync(ins[idx].path,'utf8').trim().split('\n').map(JSON.parse);let ids=idx===0?['S01','S02']:idx===1?['CH8']:['CH9'];for(const id of ids)for(const language of ['en','fi']){const selected=p.filter(x=>x.id===id&&x.language===language).sort((a,b)=>a.trial-b.trial).slice(0,id==='CH9'?16:32);assert(selected.length===(id==='CH9'?16:32),'missing cohort');for(const x of selected)all.push({...x,_stage:idx===2?'pilot':'main'});}}
 assert(all.length===224,'cohort');fs.writeFileSync(path.join(gen,'selected.json'),JSON.stringify(all));fs.writeFileSync(path.join(here,'SELECTOR.json'),JSON.stringify(all.map(p=>({id:p.id,language:p.language,trial:p.trial,stage:p._stage,key_hash:p.key_hash,source_hash:p.source_sha||p.source_hash})),null,2)+'\n');return all;}
function get(){return JSON.parse(fs.readFileSync(path.join(gen,'selected.json')))}
function reconstructed(p){let k=key(p),d=p.S.map(s=>trace(k,s,true)),pt=d.map(x=>x.out);assert(sha(pt)===(p.source_sha||p.source_hash),'source hash '+p.trial);let e=pt.map(x=>trace(k,x));assert(eq(e.map(x=>x.out),p.S),'reencrypt');return {k,pt,tr:e.map(x=>x.records)};}
function predicted(p){let {k,pt,tr}=reconstructed(p),runs=eligible(pt),out=[];for(let [i,j,x,y,n] of runs){let aa=tr[i].slice(x,x+n),bb=tr[j].slice(y,y+n), A=aa.map(z=>z.y),B=bb.map(z=>z.y);let f=arrows(A,B), base=audit(k,aa[0],bb[0]),delta=base.delta, inv=[];k.L.forEach((v,i)=>inv[v]=i);let mp=t=>t<0?-1:k.L[mod(inv[t]+delta)];let checks=aa.map((a,t)=>{let b=bb[t],v=audit(k,a,b);return {...v,fixedRaw:a.raw.every((v,i)=>mp(v)===b.raw[i]),fixedOmit:mp(a.prev)===b.prev,fixedBank:a.bank.every((v,i)=>mp(v)===b.bank[i])};});
 let suffix=null;for(let t=0;t<n;t++){let d=checks[t].delta;let ok=true;for(let u=t;u<n&&ok;u++){let m=v=>v<0?-1:k.L[mod(inv[v]+d)];ok=aa[u].bank.every((v,i)=>m(v)===bb[u].bank[i]);}if(ok){suffix=t;break;}}
 let initialSurvive=checks.every(c=>c.fixedBank),bad=checks.findIndex(c=>!c.fixedBank), sync=checks.findIndex((c,t)=>checks.slice(t).every(z=>z.context));let rawsync=checks.findIndex((c,t)=>checks.slice(t).every(z=>z.raw));
 out.push({id:p.id,language:p.language,trial:p.trial,stage:p._stage,run:[i,j,x,y,n],offset:y-x,entry_delta:delta,first_arrow_failure:f,arrow_witness:f<n?independentKernel(A,B):null,context_suffix:sync<0?null:sync,raw_suffix:rawsync<0?null:rawsync,new_map_bank_suffix:suffix,original_map_bank_survives:initialSurvive,first_bank_failure:bad<0?null:bad,context_without_bank:checks.some(c=>c.context&&!c.bank),omission_obstruction:checks.some(c=>c.context&&c.raw&&!c.omit&&!c.bank),visited_only:f===n&&!initialSurvive,checks});
 }return out;}
function validateRecord(k, previous, rec){
 let ref=trace(k,previous.concat([rec.a])).records.at(-1);return eq(ref,rec);
}
function physicalFixtures(){
 const L=Array.from({length:83},(_,i)=>i),P=L.slice(),base={A:3,L,P,h:0,step:[82,1,2],weights:[1,2,3],order:L.slice(),charts:[L.slice(),L.slice(),L.slice()]};
 let k={...base,id:'S01'}, word=[0,1,2,1,0,0,2], t=trace(k,word).records;
 assert(t.every((r,i)=>validateRecord(k,word.slice(0,i),r)),'record validator');
 for(const name of ['prev','h','q','y']){let z=JSON.parse(JSON.stringify(t[4]));if(name==='q')z.q=[2,2,2];else z[name]=(z[name]+1)%83;assert(!validateRecord(k,word.slice(0,4),z),'mutant '+name);}
 let pairs=[];for(let x=0;x<t.length;x++)for(let y=0;y<t.length;y++){let z=audit(k,t[x],t[y]);pairs.push(z);}assert(pairs.some(z=>z.bank),'physical preservation');
 let k2={...base,id:'CH9'}, a=trace(k2,[0,1,0,1,2,1]).records, b=trace(k2,[2,1,0,1,2,1]).records;
 assert(a.some((x,i)=>!audit(k2,x,b[i]).context),'context disagreement');
 let obstruction=null;for(let x of a)for(let y of b){let z=audit(k2,x,y);if(z.raw&&!z.omit&&!z.bank)obstruction=z;}assert(obstruction,'raw-preserving omission obstruction');
 function queue(q,r){let locks=0;for(let x of q)if(x>=0)for(const v of [x,(x+1)%8,(x+7)%8])locks|=1<<v;return q.slice(1).concat(locks&(1<<r)?-1:r);}
 let q1=[-1,-1,-1],q2=queue(q1,0);for(let i=0;i<12;i++){assert(!eq(q1,q2),'S01 queue convergence');q1=queue(q1,0);q2=queue(q2,0);}assert(eq(q1,[-1,-1,-1])&&eq(q2,[-1,-1,0]),'S01 period');
 let p=0,q=1;for(let i=0;i<12;i++){let ep=p<=0?1:0,eqx=q<=0?1:0; p=ep;q=eqx;assert(p!==q,'S02 zero increment');}
 return {validator_mutants:['previous_face','phase','queue','arrow'],s01_queue_period4:true,s02_zero_increment_period2:true,raw_omission_obstruction:true,context_disagreement:true,identical_state_preserves:true};
}
function fixtures(){let cases=[[[1,2,1],[4,5,4],3],[[1,2,1],[4,5,6],2],[[1,2],[4,4],1], [[],[],0]];for(const [a,b,n] of cases)assert(arrows(a,b)===n&&independentKernel(a,b)[0]===n,'fixture kernel');return {kernel_cases:cases.length,empty_runs:eligible([[],[]]).length,physical:physicalFixtures()};}
module.exports={key,trace,audit,reconstructed,eligible,fixtures,arrows,independentKernel,get,predicted};
let mode=process.argv[2];if(require.main!==module){}else if(mode==='select'){select();console.log('selected 224');}
else if(mode==='pilot'){let ps=get(),chosen=[];for(let id of ['S01','S02','CH8','CH9'])for(let lang of ['en','fi'])chosen.push(...ps.filter(p=>p.id===id&&p.language===lang).slice(0,2));let start=Date.now(),n=0;for(const p of chosen)n+=predicted(p).length;fs.writeFileSync(path.join(here,'PILOT.json'),JSON.stringify({packets:chosen.length,runs:n,seconds:(Date.now()-start)/1000,fixtures:fixtures(),status:'PILOT_PASS_CONDITIONAL_ON_EXPORT_REHEARSAL'},null,2)+'\n');console.log('pilot',chosen.length,n);}
else if(mode==='predict'){let ps=get(),fd=fs.openSync(path.join(gen,'predictions.jsonl'),'wx');for(const p of ps){for(const r of predicted(p))fs.writeSync(fd,JSON.stringify(r)+'\n');}fs.closeSync(fd);}
else throw Error('mode');
