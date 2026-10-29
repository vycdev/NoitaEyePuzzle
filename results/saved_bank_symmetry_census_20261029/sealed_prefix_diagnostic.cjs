'use strict';
// Post-mismatch diagnostic only: read exactly the already sealed byte prefix.
// Does not create a new seal, change the frozen pipeline, or confer formal PASS.
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const C=require('./census.cjs'),V=require('./validate.cjs'),physical=require('./physical.cjs');
const H=__dirname, read=p=>fs.readFileSync(path.join(H,p)),sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),assert=(v,s)=>{if(!v)throw Error(s)},mod=x=>(x%83+83)%83;
const prep=JSON.parse(read('PREPARATION_SEAL.json'));for(const f of prep.files)assert(sha(read(f.name))===f.sha256,'preparation pin '+f.name);
for(const inp of JSON.parse(read('INPUTS.json'))){let b=fs.readFileSync(inp.path);assert(b.length===inp.bytes&&sha(b)===inp.sha256,'input authentication '+inp.path);}
const seal=JSON.parse(read('PREDICTION_SEAL.json')),all=read('generated/predictions.jsonl'),buf=all.subarray(0,seal.bytes);assert(sha(buf)===seal.sha256,'prefix seal');assert(buf.at(-1)===10,'partial row');
let rows=buf.toString().trim().split('\n').map(JSON.parse);assert(rows.length===seal.runs,'sealed row count');
const selected=C.get(),last=rows.at(-1),lastIndex=selected.findIndex(p=>p.id===last.id&&p.language===last.language&&p.trial===last.trial);assert(lastIndex>=0,'unknown terminal packet');
// The terminal packet might not have finished writing at seal time, so omit it entirely.
const completed=selected.slice(0,lastIndex), keys=new Set(completed.map(p=>p.id+'/'+p.language+'/'+p.trial));
const usable=rows.filter(r=>keys.has(r.id+'/'+r.language+'/'+r.trial));
let characters=0,ticks=0,packetCounts={},witnesses={},expectedRuns=0;
for(const p of completed){
 const {k,pt,tr}=C.reconstructed(p),group=p.id+'/'+p.language,rs=usable.filter(r=>r.id===p.id&&r.language===p.language&&r.trial===p.trial);
 packetCounts[group]=(packetCounts[group]||0)+1;
 for(let i=0;i<pt.length;i++){assert(eq(physical(k,p.S[i],true),pt[i]),'physical decode');assert(eq(physical(k,pt[i],false),p.S[i]),'physical encode');characters+=pt[i].length;}
 const want=V.enum2(pt),got=rs.map(r=>r.run).sort((a,b)=>a.join(',').localeCompare(b.join(',')));assert(eq(want,got),'independent enumerator '+group+'/'+p.trial);expectedRuns+=want.length;
 const inv=[];k.L.forEach((v,i)=>inv[v]=i);
 for(const r of rs){let [i,j,x,y,n]=r.run,aa=tr[i].slice(x,x+n),bb=tr[j].slice(y,y+n),u=p.S[i].slice(x,x+n),v=p.S[j].slice(y,y+n);
  let bad=V.kernel(u,v);assert(bad[0]===r.first_arrow_failure&&eq(bad[1],r.arrow_witness?.[1]??null),'kernel '+p.trial);
  function mapping(d,z){return z<0?-1:k.L[mod(inv[z]+d)];}
  function bank(t,d){return aa[t].bank.every((z,j)=>mapping(d,z)===bb[t].bank[j]);}
  let delta=mod(bb[0].z-aa[0].z),cs=[];assert(delta===r.entry_delta,'phase');
  for(let t=0;t<n;t++){let a=aa[t],b=bb[t],d=mod(b.z-a.z),context=k.id==='S01'?eq(a.q,b.q):k.id==='S02'?true:k.id==='CH8'?a.last===b.last:(a.last===b.last&&a.second===b.second);
   let raw=a.raw.every((z,j)=>mapping(d,z)===b.raw[j]),omit=mapping(d,a.prev)===b.prev,bankNow=bank(t,d),fixedRaw=a.raw.every((z,j)=>mapping(delta,z)===b.raw[j]),fixedOmit=mapping(delta,a.prev)===b.prev,fixedBank=bank(t,delta), c={delta:d,raw,omit,bank:bankNow,context,fixedRaw,fixedOmit,fixedBank};assert(eq(c,r.checks[t]),'tick record');cs.push(c);ticks++;
  }
  let suffix=null;for(let t=0;t<n;t++){let d=cs[t].delta,ok=true;for(let z=t;z<n;z++)if(!bank(z,d)){ok=false;break;}if(ok){suffix=t;break;}}
  let cSync=cs.findIndex((c,t)=>cs.slice(t).every(z=>z.context)),rawSync=cs.findIndex((c,t)=>cs.slice(t).every(z=>z.raw)),bankFail=cs.findIndex(c=>!c.fixedBank);
  assert(suffix===r.new_map_bank_suffix&&r.context_suffix===(cSync<0?null:cSync)&&r.raw_suffix===(rawSync<0?null:rawSync)&&r.first_bank_failure===(bankFail<0?null:bankFail),'suffix/first bank');
  assert(r.original_map_bank_survives===cs.every(z=>z.fixedBank)&&r.context_without_bank===cs.some(z=>z.context&&!z.bank)&&r.omission_obstruction===cs.some(z=>z.context&&z.raw&&!z.omit&&!z.bank)&&r.visited_only===(bad[0]===n&&!cs.every(z=>z.fixedBank)),'flags');
  for(const [type,ok] of Object.entries({preserving:r.original_map_bank_survives,breaking:!r.original_map_bank_survives,visited_only:r.visited_only,omission:r.omission_obstruction,context_without_bank:r.context_without_bank,arrow_failure:bad[0]<n,no_suffix:suffix===null}))if(ok&&!witnesses[group+'/'+type])witnesses[group+'/'+type]={trial:p.trial,run:r.run,entry_delta:delta,first_arrow_failure:bad[0],arrow_witness:bad[1],first_bank_failure:r.first_bank_failure,suffix};
 }
}
assert(expectedRuns===usable.length,'run total');
let result={status:'DIAGNOSTIC_CHECKS_PASSED_FORMAL_PASS_PROHIBITED',note:'Already sealed prefix only; terminal packet omitted. No re-seal or formal regrade.',sealed_bytes:seal.bytes,sealed_rows:rows.length,excluded_terminal:{id:last.id,language:last.language,trial:last.trial,rows:rows.length-usable.length},packets:completed.length,packetCounts,characters,runs:usable.length,bank_ticks:ticks,first_failure_errors:0,bank_errors:0,groups:V.sum(usable),witnesses};
fs.writeFileSync(path.join(H,'SEALED_PREFIX_DIAGNOSTIC.json'),JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({status:result.status,packets:result.packets,runs:result.runs,characters,ticks,excluded:result.excluded_terminal,packetCounts}));
