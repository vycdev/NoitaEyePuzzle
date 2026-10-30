'use strict';
// Source-law implementation: same first-visit/inequality order as601, new donor selector.
const L=require('./legacy622.cjs'),U=require('./united622.cjs');
function span(b,n,indexes,r){const ix=indexes[String(n)]||[];if(!ix.length)return {status:'SOURCE_UNSUPPORTED'};const at=ix[r(ix.length)];return {at,tokens:Array.from(b.text.slice(at,at+n),c=>b.alphabet.indexOf(c))};}
function project(pt,b,t,which,p,mode,indexes,cap=100000,override=null){
 const {root,groups}=p.g,values=new Map(p.g.values),c=p.c,r=L.rng('united_donors:'+t+':'+which),neighbors=new Map(),donors=[],rejections=[],order=[],candidate=new Map(),intra=[];
 if(mode==='WORD'&&p.entries.some(e=>!(indexes[String(e.length)]||[]).length))return {status:'SOURCE_UNSUPPORTED',required_lengths:p.entries.map(e=>e.length)};
 for(const e of c.inequality)for(const [a,z]of [[root(e.a),root(e.b)],[root(e.b),root(e.a)]]){if(!neighbors.has(a))neighbors.set(a,new Set());neighbors.get(a).add(z);}
 function visit(v,value,at,offset,kind,entry){const a=root(v);if(!candidate.has(a)){order.push(a);candidate.set(a,{value,at,offset,kind,entry});}}
 p.entries.forEach((e,entry)=>{
  let f;if(override)f=override(entry,e);else if(mode==='WORD'){f=span(b,e.length,indexes,r);}else f=L.fragment(b,e.length,r);
  donors.push({at:f.at,length:e.length,tokens:f.tokens,entry,kind:'passage'});const local=new Map();
  for(let k=0;k<e.length;k++)for(const [i,pos]of [[e.i,e.start+k],[e.j,e.other_start+k]]){
   const v=U.node(i,pos),a=root(v);if(local.has(a)&&local.get(a).value!==f.tokens[k])intra.push({entry,body:i,position:pos,offset:k,component:a,first:local.get(a),offered:f.tokens[k]});if(!local.has(a))local.set(a,{value:f.tokens[k],offset:k});visit(v,f.tokens[k],f.at,k,'passage',entry);
  }
 });
 for(const e of c.equality)if(e.kind==='kin')for(const v of [e.a,e.b])if(!candidate.has(root(v))){const f=L.fragment(b,1,r);donors.push({at:f.at,length:1,tokens:f.tokens,kind:'kin'});visit(v,f.tokens[0],f.at,0,'kin',null);}
 for(const e of c.inequality)for(const v of [e.a,e.b])if(!candidate.has(root(v))){const f=L.fragment(b,1,r);donors.push({at:f.at,length:1,tokens:f.tokens,kind:'inequality'});visit(v,f.tokens[0],f.at,0,'inequality',null);}
 const assignment=[];
 for(const a of order){if(values.has(a))continue;let f=candidate.get(a),reject=0;
  while([...(neighbors.get(a)||[])].some(z=>values.has(z)&&values.get(z)===f.value)){
   rejections.push({component:a,value:f.value,at:f.at,offset:f.offset,kind:f.kind,entry:f.entry});if(++reject>=cap)return {status:'UNKNOWN',reason:'donor_rejection_cap',donors,donor_rejections:rejections};const q=L.fragment(b,1,r);f={value:q.tokens[0],at:q.at,offset:0,kind:'retry',entry:null};
  }values.set(a,f.value);assignment.push({component:a,...f,rejected:reject});
 }
 const z=L.copy(pt);for(const [a,vs]of groups)if(values.has(a))for(const v of vs)z[Math.floor(v/1000)][v%1000]=values.get(a);
 const overwrites=[];
 for(const f of donors.filter(f=>f.kind==='passage')){const e=p.entries[f.entry];for(let k=0;k<e.length;k++)for(const [i,pos]of [[e.i,e.start+k],[e.j,e.other_start+k]])if(z[i][pos]!==f.tokens[k])overwrites.push({entry:f.entry,body:i,position:pos,offset:k,component:root(U.node(i,pos)),offered:f.tokens[k],final:z[i][pos]});}
 for(const e of c.equality)if(z[Math.floor(e.a/1000)][e.a%1000]!==z[Math.floor(e.b/1000)][e.b%1000])throw Error('projection equality');
 for(const e of c.inequality)if(z[Math.floor(e.a/1000)][e.a%1000]===z[Math.floor(e.b/1000)][e.b%1000])throw Error('projection inequality');
 return {status:'ok',pt:z,placement:p.entries.map(e=>({...e,clipped_links:0,retained_links:e.length})),donors,assignment,donor_rejections:rejections,intra_span_conflicts:intra,overwritten_coordinates:overwrites,planning:{attempts:p.attempts,rejected:p.rejected}};
}
module.exports={project,span};
