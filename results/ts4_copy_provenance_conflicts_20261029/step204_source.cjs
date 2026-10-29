'use strict';
const ROOT='/Users/vycdev/code/NoitaEyePuzzle-lane2';
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),B=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const W=require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');
const E=require('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/ts_frame_complete_screen_20261029/encoders.cjs');
const H=require('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/ts_frame_complete_screen_20261029/worker.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20];
const eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('semantic mismatch');};
function source(trial,namespace){
 E.setNamespace(namespace); const b=B.load()[trial%9],A=b.alphabet.length,r=R.A.rng(202610292314+300000000+trial*107);
 const start=r.below(b.text.length-400),base=Array.from(b.text.slice(start,start+400),x=>b.alphabet.indexOf(x));
 let ops=[],nodes=[],state=R.LENGTHS.map(n=>Array(n));
 function root(type,value,address,op,offset){const id=nodes.length;nodes.push({id,type,value,address,op,offset,parent:null});return id;}
 function write(type,body,pos,value,parent,address,op,offset){let id=nodes.length; nodes.push({id,type,value,address,op,offset,parent,body,pos,previous:state[body][pos]??null});state[body][pos]=id;}
 function operation(type,extra={}){const id=ops.length;ops.push({id,type,...extra});return id;}
 let op=operation('background',{start});const anchors=base.map((v,t)=>root('background_source',v,start+t,op,t));
 for(let i=0;i<9;i++)for(let t=0;t<state[i].length;t++)write('background_copy',i,t,base[t],anchors[t],start+t,op,t);
 const pair=R.ids(9).map(()=>Array(9).fill(0));let k=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
 for(let t=0;t<=24;t++){const seen=new Set();for(let i=0;i<9;i++)if(!seen.has(i)){const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>seen.add(j));const groups=[],done=new Set();for(let a of parent)if(!done.has(a)){const g=parent.filter(j=>j===a||pair[a][j]>t);g.forEach(j=>done.add(j));groups.push(g);}
 if(groups.length>1){const letters=R.sample(R.ids(A),groups.length,r);groups.forEach((g,q)=>{let o=operation('tree_split',{t,members:g}),a=root('tree_letter',letters[q],null,o,0);g.forEach(j=>write('tree_copy',j,t,letters[q],a,null,o,0));});}
 else if(parent.length>1){const src=state[parent[0]][t],v=nodes[src].value;let o=operation('tree_propagate',{t,members:parent,from:parent[0]});parent.forEach(j=>write('tree_propagate',j,t,v,src,nodes[src].address,o,0));}
 }}
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<state[i].length;t++)if(r.below(100)<12){let a=r.below(A-1);if(a>=nodes[state[i][t]].value)a++;let o=operation('substitution',{body:i,pos:t});write('substitution',i,t,a,null,null,o,0);}
 let pt=state.map(row=>row.map(id=>nodes[id].value));let raw=W.totalEye(trial,.6);const p=require(ROOT+'/scripts/fingerprint_catalogue_20261029.cjs').source(trial,0);eq(pt,p.pt);
 const rr=R.A.rng(202610290103+500000000+trial*137),rf=R.A.rng(202610290201+700000000+trial*151),originalL=24+rr.below(17),motifStart=rr.below(b.text.length-originalL),L=Math.min(originalL,30),tokens=Array.from(b.text.slice(motifStart,motifStart+L),x=>b.alphabet.indexOf(x));
 const events=[];let optional=0;for(let i=0;i<9;i++){const on=rr.below(1000000)<600000;if(on){optional++;let at=OPEN[i]+1+rr.below(state[i].length-OPEN[i]-originalL);if(![1,2].includes(i))events.push({phrase:0,body:i,at,source:motifStart,tokens});}}
 [1,2].forEach((body,k)=>{let lo=OPEN[body]+1,hi=state[body].length-L-[30,35][k],at=lo+rf.below(hi-lo+1);for(let pos of [at,at+[30,35][k]])events.push({phrase:0,body,at:pos,source:motifStart,tokens});});eq(events,raw.events);eq(optional,raw.optional_count);
 op=operation('motif_source',{start:motifStart,length:L});const ma=tokens.map((v,t)=>root('motif_source',v,motifStart+t,op,t));
 for(const e of events){op=operation([1,2].includes(e.body)?'forced_motif':'optional_motif',{body:e.body,at:e.at,source:motifStart,length:L});for(let t=0;t<L;t++)write('motif_copy',e.body,e.at+t,tokens[t],ma[t],motifStart+t,op,t);}
 eq(state.map(row=>row.map(id=>nodes[id].value)),raw.pt);
 const forks=[];for(let t=0;t<=24;t++){const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>done.add(j));const children=[],used=new Set();for(let j of parent)if(!used.has(j)){const g=parent.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>used.add(h));children.push(g);}if(children.length>1)forks.push({fork:t,parent,children});}}
 const er=E.rng('source','TB3',trial),plans=[];let accepted;
 for(let attempt=1;attempt<=100000;attempt++){let temp=state.map(row=>row.map(id=>nodes[id].value)),edits=[];for(const f of forks){let members=f.children[er.below(f.children.length)],at=f.fork+1,L=3,start=er.below(b.text.length-L+1),tokens=Array.from(b.text.slice(start,start+L),x=>b.alphabet.indexOf(x));for(let i of members)temp[i].splice(at,L,...tokens);edits.push({...f,members,at,L,start,tokens});}let good=JSON.stringify(temp.flatMap((s,i)=>temp.slice(i+1).map(t=>R.lcp(s,t))))===JSON.stringify(R.PREFIX);plans.push({attempt,accepted:good,edits});if(good){accepted=edits;break;}}
 if(!accepted)throw Error('cap');for(const e of accepted){op=operation('BE3',{attempt:plans.length,members:e.members,at:e.at,start:e.start,length:3});const anchors=e.tokens.map((v,t)=>root('BE3_source',v,e.start+t,op,t));for(let i of e.members)for(let t=0;t<3;t++)write('BE3_copy',i,e.at+t,e.tokens[t],anchors[t],e.start+t,op,t);}
 pt=state.map(row=>row.map(id=>nodes[id].value));E.setNamespace(namespace);let h=H.source(trial);eq(pt,h.pt);eq(accepted,h.edits);eq(plans.length,h.attempts);eq(raw.book,h.book);
 return {trial,namespace,book:h.book,pt,ops,nodes,state,plans};
}
module.exports={source};
