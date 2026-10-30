'use strict';
const L=require('./legacy622.cjs');
const flatten=pt=>pt.flat(),node=(i,k)=>i*1000+k;
function constraints(pt,entries){
 const equality=[],inequality=[],fixed=[];
 const add=(i,j,a,b,same)=>{for(let k=a;k<b;k++)(same?equality:inequality).push({a:node(i,k),b:node(j,k),kind:'kin',i,j,k});};
 add(0,1,0,24,true);add(0,1,24,28,false);add(0,1,28,32,true);add(0,1,32,36,false);add(0,1,36,49,true);
 add(6,8,0,20,true);add(6,8,20,22,false);add(6,8,22,53,true);
 for(let i=0;i<9;i++)for(let k=0;k<25;k++)fixed.push({at:node(i,k),value:pt[i][k]});
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){let d=0;while(d<Math.min(pt[i].length,pt[j].length)&&pt[i][d]===pt[j][d])d++;if(d<25)inequality.push({a:node(i,d),b:node(j,d),kind:'fork',i,j,k:d});}
 entries.forEach((e,n)=>{for(let k=0;k<e.length;k++)equality.push({a:node(e.i,e.start+k),b:node(e.j,e.other_start+k),kind:'passage',entry:n,k});});
 return {equality,inequality,fixed};
}
function solveGraph(pt,c){
 const parent=new Map(),root=x=>{if(!parent.has(x))parent.set(x,x);while(parent.get(x)!==x){parent.set(x,parent.get(parent.get(x)));x=parent.get(x);}return x;};
 for(let i=0;i<9;i++)for(let k=0;k<pt[i].length;k++)root(node(i,k));
 for(const e of c.equality)parent.set(root(e.b),root(e.a));
 const groups=new Map();for(const v of parent.keys()){const a=root(v);if(!groups.has(a))groups.set(a,[]);groups.get(a).push(v);}
 const values=new Map(),origin=new Map();
 function path(a,b){const adj=new Map();c.equality.forEach((e,i)=>{for(const [x,y]of [[e.a,e.b],[e.b,e.a]]){if(!adj.has(x))adj.set(x,[]);adj.get(x).push([y,i]);}});const queue=[a],prev=new Map([[a,null]]);for(let q=0;q<queue.length&&!prev.has(b);q++)for(const [y,i]of adj.get(queue[q])||[])if(!prev.has(y)){prev.set(y,[queue[q],i]);queue.push(y);}let z=b,out=[];while(z!==a){const [v,i]=prev.get(z);out.push({from:v,to:z,equality_index:i});z=v;}return out.reverse();}
 for(const f of c.fixed){const a=root(f.at);if(values.has(a)&&values.get(a)!==f.value)return {status:'CONSTRAINT_INFEASIBLE',certificate:{type:'fixed_conflict',left:origin.get(a),right:f,path:path(origin.get(a).at,f.at)}};values.set(a,f.value);origin.set(a,f);}
 for(let i=0;i<c.inequality.length;i++){const e=c.inequality[i];if(root(e.a)===root(e.b))return {status:'CONSTRAINT_INFEASIBLE',certificate:{type:'inequality_conflict',inequality_index:i,path:path(e.a,e.b)}};if(values.has(root(e.a))&&values.has(root(e.b))&&values.get(root(e.a))===values.get(root(e.b)))return {status:'CONSTRAINT_INFEASIBLE',certificate:{type:'fixed_inequality_conflict',inequality_index:i,left:origin.get(root(e.a)),right:origin.get(root(e.b)),left_path:path(e.a,origin.get(root(e.a)).at),right_path:path(e.b,origin.get(root(e.b)).at)}};}
 return {status:'FEASIBLE',root,groups,values};
}
function propose(pt,layout,r){return layout.map(x=>{const e={...x};e.i=r(9);e.j=r(8);if(e.j>=e.i)e.j++;if(e.i>e.j)[e.i,e.j]=[e.j,e.i];e.start=25+r(pt[e.i].length-25-e.length+1);e.other_start=25+r(pt[e.j].length-25-e.length+1);return e;});}
function plan(pt,layout,which,t,cap=4096){
 const r=L.rng('passages:'+t+':'+which),rejected=[];
 for(let attempt=0;attempt<(which==='E'?1:cap);attempt++){
  const entries=which==='E'?layout.map(e=>({...e})):propose(pt,layout,r),c=constraints(pt,entries),g=solveGraph(pt,c);
  if(g.status==='FEASIBLE')return {status:g.status,entries,c,g,attempts:attempt+1,rejected};
  rejected.push({attempt:attempt+1,entries,certificate:g.certificate});
  if(which==='E')return {status:g.status,entries,c,attempts:1,rejected,certificate:g.certificate};
 }
 return {status:'UNKNOWN',attempts:cap,rejected};
}
function assign(pt,b,t,which,p){
 const {root,groups,values}=p.g,c=p.c,r=L.rng('united_donors:'+t+':'+which),neighbors=new Map(),donors=[],rejections=[];
 for(const e of c.inequality)for(const [a,z]of [[root(e.a),root(e.b)],[root(e.b),root(e.a)]]){if(!neighbors.has(a))neighbors.set(a,new Set());neighbors.get(a).add(z);}
 const order=[],candidate=new Map();
 function visit(v,value,at,offset,kind){const a=root(v);if(!candidate.has(a)){order.push(a);candidate.set(a,{value,at,offset,kind});}}
 for(const e of p.entries){const f=L.fragment(b,e.length,r);donors.push({at:f.at,length:e.length});for(let k=0;k<e.length;k++){visit(node(e.i,e.start+k),f.tokens[k],f.at,k,'passage');visit(node(e.j,e.other_start+k),f.tokens[k],f.at,k,'passage');}}
 for(const e of c.equality)if(e.kind==='kin')for(const v of [e.a,e.b])if(!candidate.has(root(v))){const f=L.fragment(b,1,r);donors.push({at:f.at,length:1});visit(v,f.tokens[0],f.at,0,'kin');}
 for(const e of c.inequality)for(const v of [e.a,e.b])if(!candidate.has(root(v))){const f=L.fragment(b,1,r);donors.push({at:f.at,length:1});visit(v,f.tokens[0],f.at,0,'inequality');}
 const receipts=[];
 for(const a of order){if(values.has(a))continue;let f=candidate.get(a),reject=0;
  for(;;){if(![...(neighbors.get(a)||[])].some(z=>values.has(z)&&values.get(z)===f.value))break;
   reject++;rejections.push({component:a,value:f.value,at:f.at,offset:f.offset});if(reject>=100000)return {status:'UNKNOWN',reason:'donor_rejection_cap',rejections,donors};const q=L.fragment(b,1,r);f={value:q.tokens[0],at:q.at,offset:0,kind:'retry'};
  }values.set(a,f.value);receipts.push({component:a,...f,rejected:reject});
 }
 const z=L.copy(pt);for(const [a,vs]of groups)if(values.has(a))for(const v of vs)z[Math.floor(v/1000)][v%1000]=values.get(a);
 for(const e of c.equality)if(z[Math.floor(e.a/1000)][e.a%1000]!==z[Math.floor(e.b/1000)][e.b%1000])throw Error('U equality');
 for(const e of c.inequality)if(z[Math.floor(e.a/1000)][e.a%1000]===z[Math.floor(e.b/1000)][e.b%1000])throw Error('U inequality');
 L.intended(z,2);
 const sizes=[...groups.values()].map(v=>v.length).sort((a,b)=>b-a),unique=new Set(c.equality.map(e=>[e.a,e.b].sort((a,b)=>a-b).join(':')));
 return {status:'ok',pt:z,placement:p.entries.map(e=>({...e,clipped_links:0,retained_links:e.length})),assignment:receipts,donors,donor_rejections:rejections,planning:{attempts:p.attempts,rejected:p.rejected},constraint_audit:{equality_links:c.equality.length,passage_links:p.entries.reduce((n,e)=>n+e.length,0),inequalities:c.inequality.length,fixed:c.fixed.length,component_sizes:sizes,unique_equality_edges:unique.size,implied_pair_equalities:sizes.reduce((n,s)=>n+s*(s-1)/2,0),implied_extra_equalities:sizes.reduce((n,s)=>n+s*(s-1)/2,0)-unique.size,changed_positions:flatten(z).filter((v,i)=>v!==flatten(pt)[i]).length}};
}
module.exports={constraints,solveGraph,plan,assign,propose,node};
