'use strict';
const crypto=require('crypto'),assert=require('assert');
const R=require('../../scripts/related_text_models_20261025.cjs'),Books=require('../../scripts/repetition_structure_20261029.cjs'),Q=require('../../scripts/s2_robust_null_20261029.cjs'),Factory=require('../marathon18_late_resync_20261029/source.cjs');
const OPEN=require('../../scripts/idea_marathon_5_20261028.cjs').OPEN,ids=R.ids;
function reconstruct(id){
 const b=Books.load()[id%9],A=b.alphabet.length,r=R.A.rng(202610292314+300000000+id*107),start=r.below(b.text.length-400);
 const pt=R.LENGTHS.map(n=>Array.from(b.text.slice(start,start+n),x=>b.alphabet.indexOf(x))),base=pt.map(x=>x.slice()), log=[];
 const pair=ids(9).map(()=>Array(9).fill(0));let z=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[z++];
 for(let t=0;t<=24;t++){
  const seen=new Set();for(let i=0;i<9;i++)if(!seen.has(i)){
   const parent=ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>seen.add(j));const groups=[],done=new Set();
   for(const a of parent)if(!done.has(a)){const g=parent.filter(j=>j===a||pair[a][j]>t);g.forEach(j=>done.add(j));groups.push(g)}
   if(groups.length>1){const letters=R.sample(ids(A),groups.length,r);groups.forEach((g,q)=>g.forEach(j=>{pt[j][t]=letters[q];log.push(['fork',j,t,letters[q]])}))}
   else if(parent.length>1){const v=pt[parent[0]][t];parent.forEach(j=>{pt[j][t]=v;log.push(['inherited',j,t,v])})}
  }
 }
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<pt[i].length;t++)if(r.below(100)<12){let a=r.below(A-1);if(a>=pt[i][t])a++;pt[i][t]=a;log.push(['baseline_edit',i,t,a])}
 const baseline=Q.source(id,'A');const copy=pt.map(s=>s.map(()=>null));
 const mr=R.A.rng(202610290103+500000000+id*137),fr=R.A.rng(202610290201+700000000+id*151);
 const originalL=24+mr.below(17),source=mr.below(b.text.length-originalL),L=Math.min(originalL,30);
 const tokens=Array.from(b.text.slice(source,source+L),c=>b.alphabet.indexOf(c)),events=[];
 for(let i=0;i<9;i++){const on=mr.below(1000000)<600000;if(on){const at=OPEN[i]+1+mr.below(pt[i].length-OPEN[i]-originalL);if(i!==1&&i!==2)events.push({phrase:0,body:i,at,source,tokens})}}
 [1,2].forEach((body,k)=>{const lo=OPEN[body]+1,hi=pt[body].length-L-[30,35][k],at=lo+fr.below(hi-lo+1);for(const pos of [at,at+[30,35][k]])events.push({phrase:0,body,at:pos,source,tokens})});
 assert.deepStrictEqual(events,baseline.events);
 for(const e of events)for(let x=0;x<e.tokens.length;x++){let t=e.at+x;pt[e.body][t]=e.tokens[x];copy[e.body][t]=[e.phrase,e.source+x];log.push(['motif',e.body,t,e.tokens[x],e.phrase,e.source+x])}
 assert.deepStrictEqual(pt,baseline.pt);
 const seed=crypto.createHash('sha256').update(JSON.stringify([336000000,'source','TB3',id])).digest().readUInt32LE(0),rr=R.A.rng(seed),forks=[];
 for(let t=0;t<=24;t++){const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){const parent=ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>done.add(j));const children=[],used=new Set();for(const j of parent)if(!used.has(j)){const g=parent.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>used.add(h));children.push(g)}if(children.length>1)forks.push({fork:t,parent,children})}}
 let rejected=0, result, rejected_plans=[];
 for(let attempt=1;attempt<=100000;attempt++){
  const x=pt.map(s=>s.slice()),cp=copy.map(s=>s.slice()),writes=[];
  for(const f of forks){const members=f.children[rr.below(f.children.length)],L=3,at=f.fork+1,src=rr.below(b.text.length-L+1),tokens=Array.from(b.text.slice(src,src+L),c=>b.alphabet.indexOf(c));
   for(const i of members)for(let k=0;k<L;k++){const t=at+k;writes.push(['BE3',i,t,tokens[k],cp[i][t]!==null,x[i][t]===tokens[k]]);x[i][t]=tokens[k];cp[i][t]=null}
  }
  const tree=x.flatMap((s,i)=>x.slice(i+1).map(t=>R.lcp(s,t)));
  if(JSON.stringify(tree)!==JSON.stringify(R.PREFIX)){rejected++;rejected_plans.push(writes);continue}result={pt:x,copy:cp,writes};break;
 }
 assert(result);const oracle=Factory.packet({id:'TB3',m:16,level:3,c:.015673386,trial:id,source_trial:id,key_trial:id});
 assert.deepStrictEqual(result.pt,oracle.pt);assert.strictEqual(rejected,oracle.rejections.opening_tree);
 return {id,book:baseline.book,alphabet:b.alphabet,base_start:start,base,pt:result.pt,copy:result.copy,writes:log.concat(result.writes),rejected,rejected_plans,oracle_key:oracle.key};
}
module.exports={reconstruct};
