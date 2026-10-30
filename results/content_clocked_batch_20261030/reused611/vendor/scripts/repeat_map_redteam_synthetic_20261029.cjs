'use strict';
// Stages3/4: public synthetic inputs only. No Eye message or map file opens.
const fs=require('fs'),path=require('path');
const R=require('./related_text_models_20261025.cjs'),D=require('./isomorph_selection_matched_20261028.cjs');
const X=require('./repeat_map_20261029.cjs'),B=require('./repetition_structure_20261029.cjs');
const P=require('./fingerprint_catalogue_20261029.cjs'),F=require('./family_discrimination_20261027.cjs');
const OPEN=require('./idea_marathon_5_20261028.cjs').OPEN;
const OUT=path.resolve(__dirname,'../results/repeat_map_redteam_20261029'),GEN=OUT+'/generated';
const clock=require('./repeat_map_redteam_null_20261029.cjs').clock;
function eyeVariant(trial){
 const a=B.plant(trial,'R1',.6),r=R.A.rng(202610290201+700000000+trial*151);
 if(!a.events.length)return {status:'UNPACKABLE',trial,reason:'zero original copies'};
 const q=a.events[0],L=Math.min(q.tokens.length,30),tokens=q.tokens.slice(0,L),pair=[1,2],lags=[30,35];
 // A cap at30 is frozen before results; preserves motif source and all other R1 memberships.
 const events=a.events.filter(e=>!pair.includes(e.body)).map(e=>({...e,tokens})),pt=P.source(trial,0).pt.map(s=>s.slice());
 pair.forEach((i,k)=>{const lo=OPEN[i]+1,hi=pt[i].length-L-lags[k];R.assert(hi>=lo,'eye geometry');const at=lo+r.below(hi-lo+1);for(const pos of [at,at+lags[k]])events.push({...q,body:i,at:pos,tokens});});
 for(const e of events)pt[e.body].splice(e.at,L,...e.tokens);
 for(const e of events)R.eq(pt[e.body].slice(e.at,e.at+L),e.tokens);
 R.eq(pt.map(s=>s.length),R.LENGTHS);R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 for(let i=0;i<9;i++)R.eq(pt[i].slice(0,OPEN[i]+1),a.pt[i].slice(0,OPEN[i]+1));
 return {...a,pt,events,pair,lags,motif_length:L,original_motif_length:q.tokens.length};
}
function measure(p,variant,mi,trial){
 const k=P.makeKey(B.cells[mi],p.alphabet.length,trial+3000000),S=p.pt.map(s=>F.encode(k,s));
 S.forEach((s,i)=>R.eq(F.decode(k,s),p.pt[i]));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'no doubles');
 const H=D.detect(S).canonical,g=X.graph(S.map(s=>s.length),H),flat=p.pt.flat(),correct=c=>c.every(n=>flat[n]===flat[c[0]]),bySize={};
 let allCorrect=0,sameTrue=0,sameTotal=0;
 const body=n=>g.starts.findLastIndex(s=>s<=n);
 for(const c of g.classes){const n=c.length,ok=correct(c);bySize[n]??={correct:0,total:0};bySize[n].correct+=ok;bySize[n].total++;allCorrect+=ok;
  for(let a=0;a<n;a++)for(let b=a+1;b<n;b++)if(body(c[a])===body(c[b])){sameTotal++;sameTrue+=flat[c[a]]===flat[c[b]];}
 }
 const hits=X.selfDetect(S);let unlinked=0,notFully=0;for(const h of hits){const q=X.implied(h,g);unlinked+=q.implied_positions===0;notFully+=!q.fully_implied;}
 const byPair=new Map();for(const h of H){const key=h.i+','+h.j;if(!byPair.has(key))byPair.set(key,new Set());byPair.get(key).add(h.offset);}
 let gaps=false;const offsetSets=[];
 for(const [pair,os] of byPair){const vals=[...os].sort((a,b)=>a-b);offsetSets.push({pair,offsets:vals});const ss=new Set(vals);for(const v of vals)if(ss.has(v+30)&&ss.has(v+35)&&ss.has(v+65))gaps=true;}
 let four=null;
 if(p.pair){const ee=p.events.filter(e=>p.pair.includes(e.body));R.eq(ee.length,4);let covered=0,entirely=0,allPresentCorrect=0;const classByRoot=new Map(g.classes.map(c=>[g.root(c[0]),c]));
  for(let t=0;t<ee[0].tokens.length;t++){
   const nodes=ee.map(e=>g.node(e.body,e.at+t)),root=g.root(nodes[0]),linked=nodes.every(n=>g.root(n)===root);covered+=linked;
   const pure=linked&&correct(classByRoot.get(root));entirely+=pure;
   allPresentCorrect+=nodes.every(n=>{const c=classByRoot.get(g.root(n));return !c||correct(c);});
  }
  const L=ee[0].tokens.length;four={positions:L,fully_linked_positions:covered,entirely_correct_four_copy_classes:entirely,all_four_core_positions_uncontaminated:allPresentCorrect,fully_covered:covered===L,fully_correct_and_covered:entirely===L};
 }
 return {row:{variant,mi,mechanism:B.cells[mi].name,trial,book:p.book,passages:H.length,max_offsets:X.maxOffsets(H),gaps_30_5_30:gaps,...X.precision(g,p.pt),
  by_size:bySize,all_classes:{correct:allCorrect,total:g.classes.length},same_body:{correct:sameTrue,total:sameTotal},total_self:hits.length,not_fully_linked_self:notFully,wholly_unlinked_self:unlinked,four_copy:four,
  motif_length:p.motif_length??p.events[0]?.tokens.length,original_motif_length:p.original_motif_length,offset_sets:offsetSets},
  packet:{variant,mi,trial,S,H,pt:p.pt,events:p.events,pair:p.pair}};
}
function plant(trial,variant){return variant==='multi'?X.variant(trial):variant==='eye'?eyeVariant(trial):B.plant(trial,'R1',.6);}
function run(){
 const stage=process.argv[2];clock('3_'+stage+'_before');
 if(stage==='packing'){
  const out={};for(const variant of ['multi','eye']){const rows=[];for(let t=0;t<200;t++){const p=plant(9240000+t,variant);rows.push({trial:9240000+t,status:p.status,motif_length:p.events?.[0]?.tokens.length,original_motif_length:p.original_motif_length});}out[variant]={fit:rows.filter(q=>q.status==='ok').length,n:200,rows};}
  fs.writeFileSync(OUT+'/PACKING.json',JSON.stringify(out,null,2)+'\n');console.log(JSON.stringify(Object.fromEntries(Object.entries(out).map(([k,v])=>[k,{fit:v.fit,n:v.n}]))));
 }else{
  const pilot=stage==='power',variants=pilot?['multi','eye']:['multi','eye','control'],n=pilot?16:64;
  if(!pilot)R.assert(JSON.parse(fs.readFileSync(OUT+'/POWER.json')).pass,'power prerequisite');
  const fd=fs.openSync(GEN+'/'+stage+'_packets.jsonl','wx'),rows=[];
  for(const variant of variants)for(let t=0;t<n;t++){
   const mi=t<n/2?3:4,trial=(pilot?9250000:variant==='multi'?9260000:variant==='eye'?9270000:9280000)+t;
   const p=plant(trial,variant);if(p.status!=='ok'){rows.push({variant,mi,trial,status:p.status});continue;}
   const q=measure(p,variant,mi,trial);rows.push(q.row);fs.writeSync(fd,JSON.stringify(q.packet)+'\n');
  }fs.closeSync(fd);fs.writeFileSync(GEN+'/'+stage+'_rows.json',JSON.stringify(rows)+'\n');console.log(JSON.stringify({stage,n:rows.length,variants}));
 }
 clock('3_'+stage+'_after');
}
if(require.main===module)run();module.exports={eyeVariant,measure,plant};
