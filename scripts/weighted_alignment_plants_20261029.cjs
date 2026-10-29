'use strict';
// Synthetic-only adapter. This entry point never opens Eye messages or map packets.
const fs=require('fs'),path=require('path');
const reads=new Set(),originalRead=fs.readFileSync;
fs.readFileSync=function(file,...args){
 const name=path.resolve(String(file));
 if(name.includes('/scratch/')||name.endsWith('/data/derived/messages.json')||/\/(MAPS|MAP|REBUILD|DETECTOR_REPLAY)\.json$/.test(name))throw Error('forbidden synthetic-stage input '+name);
 reads.add(name);return originalRead.call(this,file,...args);
};
const E=require('./repeat_map_redteam_synthetic_20261029.cjs');
const B=require('./repetition_structure_20261029.cjs');
const P=require('./fingerprint_catalogue_20261029.cjs');
const R=require('./related_text_models_20261025.cjs');
const F=require('./family_discrimination_20261027.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
const OPEN=require('./idea_marathon_5_20261028.cjs').OPEN;
const OUT=path.resolve(__dirname,'../results/weighted_alignment_20261029');
function plant(trial,variant,shrink=0){
 if(variant==='control')return B.plant(trial,'R1',0);
 const p=E.eyeVariant(trial);if(p.status!=='ok'||variant==='eye')return p;
 const r=R.A.rng(202610290329+trial*163),b=B.load()[trial%9];
 const count=shrink?2:2+trial%3;
 for(let attempt=1;attempt<=4096;attempt++){
  const used=p.pt.map((s,i)=>s.map((_,t)=>t<=OPEN[i]));
  for(const e of p.events)for(let t=0;t<e.tokens.length;t++)used[e.body][e.at+t]=true;
  const extra=[];let good=true;
  for(let j=0;j<count;j++){
   const L=12+(trial+5*j)%(shrink===2?4:shrink===1?8:12),source=r.below(b.text.length-L);
   const tokens=Array.from(b.text.slice(source,source+L),x=>b.alphabet.indexOf(x));
   const slots=[];for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t+L<=used[i].length;t++)if(!used[i].slice(t,t+L).some(Boolean))slots.push([i,t]);
   if(!slots.length){good=false;break;}
   const [i,t]=slots[r.below(slots.length)];for(let z=t;z<t+L;z++)used[i][z]=true;
   const other=slots.filter(([k,u])=>(k!==i||Math.abs(t-u)>=Math.max(8,L))&&!used[k].slice(u,u+L).some(Boolean));
   if(!other.length){good=false;break;}
   const [k,u]=other[r.below(other.length)];for(let z=u;z<u+L;z++)used[k][z]=true;
   for(const [body,at]of [[i,t],[k,u]])extra.push({phrase:100+j,body,at,source,tokens,short:true});
  }
  if(!good)continue;
  const pt=p.pt.map(s=>s.slice());for(const e of extra)pt[e.body].splice(e.at,e.tokens.length,...e.tokens);
  const events=p.events.concat(extra);for(const e of events)R.eq(pt[e.body].slice(e.at,e.at+e.tokens.length),e.tokens);
  R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
  return {...p,pt,events,extra_count:count,packing_attempts:attempt};
 }
 return {status:'UNPACKABLE',trial,reason:'extra geometry',packing_attempts:4096};
}
function packet(trial,mi,variant,shrink=0){
 const p=plant(trial,variant,shrink);R.assert(p.status==='ok','unpackable trial '+trial);
 const k=P.makeKey(B.cells[mi],p.alphabet.length,trial+3000000),S=p.pt.map(s=>F.encode(k,s));
 S.forEach((s,i)=>R.eq(F.decode(k,s),p.pt[i]));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'no doubles');
 return {trial,mi,mechanism:B.cells[mi].name,variant,shrink,book:p.book,S,pt:p.pt,events:p.events,cuts:D.trimStarts(S),H:D.detect(S).canonical,packing_attempts:p.packing_attempts||1};
}
function main(){
 const stage=process.argv[2],config=JSON.parse(fs.readFileSync(OUT+'/PROTOCOL.json'));
 if(stage==='packing'){
  const rows=[];let shrink=0;
  for(const variant of ['eye','short']){
   for(;;){const base=variant==='eye'?12000000:12001000+1000*shrink,detail=[];
    for(let t=0;t<200;t++){const p=plant(base+t,variant,shrink);detail.push({trial:base+t,status:p.status,attempts:p.packing_attempts||1});}
    const fit=detail.filter(x=>x.status==='ok').length;rows.push({variant,shrink,fit,n:200,max_attempts:Math.max(...detail.map(x=>x.attempts)),detail});
    if(fit>=190)break;if(variant==='eye'||shrink===2)throw Error('packing gate failed');shrink++;
   }
  }
  fs.writeFileSync(OUT+'/PACKING.json',JSON.stringify({pass:true,shrink,rows},null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(rows.map(({detail,...r})=>r)));return;
 }
 const shrink=JSON.parse(fs.readFileSync(OUT+'/PACKING.json')).shrink;
 const jobs=[];
 if(stage==='training')for(let t=0;t<16;t++)jobs.push({trial:12100000+t,mi:t<8?3:4,variant:'short'});
 else if(stage==='pilot')for(let mi of [3,4])for(let variant of ['short','control'])for(let t=0;t<16;t++)jobs.push({trial:12200000+(mi-3)*1000+(variant==='control'?2000:0)+t,mi,variant});
 else if(stage==='validation')for(let mi of [3,4])for(let variant of ['short','control'])for(let t=0;t<(variant==='control'?32:64);t++)jobs.push({trial:12300000+(mi-3)*1000+(variant==='control'?2000:0)+t,mi,variant});
 else throw Error('stage');
 const file=OUT+'/generated/'+stage+'_packets.jsonl',fd=fs.openSync(file,'wx');
 for(const job of jobs)fs.writeSync(fd,JSON.stringify(packet(job.trial,job.mi,job.variant,shrink))+'\n');
 fs.closeSync(fd);console.log(JSON.stringify({stage,packets:jobs.length,characters:jobs.length*R.LENGTHS.reduce((a,b)=>a+b,0),all_roundtrips:true}));
}
module.exports={plant,packet};if(require.main===module){main();fs.writeFileSync(OUT+'/IO_'+process.argv[2]+'.json',JSON.stringify({reads:[...reads].sort(),forbidden_guard:true},null,2)+'\n');}
