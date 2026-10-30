'use strict';
const fs=require('fs'),M=require('./machines710.cjs'),same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function fail(s){throw Error(s);}
function assert(v,s){if(!v)fail(s);}
function selected(){let rows=[];
 for(const n of[7,11])for(const id of['PAIR_CAGE','PAIR_HINGE']){
  const k=M.key(id,n,2,710010000+n),U=M.actions(k);let ticks=0,cov=0;
  for(const w of M.words(2,9)){let a=M.codec(k,w).out;assert(same(M.codec(k,a,true).out,w),'roundtrip');assert(a.every((x,t)=>!t||x!==a[t-1]),'double');ticks+=w.length;}
  for(const h of U)for(const[a,u]of h.entries())assert(u.slice(0,k.A).every(p=>p!==a),'read proof');
  const prefix=M.words(2,3),common=M.words(2,7).filter(w=>w.length===7);
  for(const p of prefix)for(const q of prefix){let x=M.codec(k,p),y=M.codec(k,q);
   // One fixed sigma after flushing; it must work across ALL continuations.
   for(const first of[0,1]){let xx=M.codec(k,[first],false,x),yy=M.codec(k,[first],false,y),sigma=[];for(let i=0;i<n;i++)sigma[xx.D[i]]=yy.D[i];
    for(const w of common){let a=M.codec(k,w,false,xx).out,b=M.codec(k,w,false,yy).out;assert(a.every((v,t)=>sigma[v]===b[t]),'covariance');cov+=w.length;}
   }
  }
  let periodic=[];for(let p=1;p<=12;p++)if(p!==n){let s=Array.from({length:p},()=>new Set()),w=Array(n*p).fill(0),v=M.codec(k,w).out;v.forEach((x,t)=>s[t%p].add(x));assert(s.every(x=>x.size===n),'support');periodic.push(p);}
  const wrong=M.codec(k,Array(3).fill(0),false,null,'identity_update').out;assert(wrong[0]===wrong[1],'fault witness');
  rows.push({id,N:n,A:2,roundtrip_characters:ticks,covariant_ticks:cov,periodic_full_support_p:periodic,no_double_all_action_rows:true,identity_update_mutant_rejected:true});
 }
 return rows;}
function closure(base,cap,partial=false){let bad=[],total=base**3;
 for(let d=1;d<total;d++){let ds=[d%base,Math.floor(d/base)%base,Math.floor(d/base**2)],w=null;
  for(let x=0;x<cap;x++){let y;if(partial)y=((x%(base**2)+d%(base**2))%(base**2))+(base**2)*((Math.floor(x/(base**2))+Math.floor(d/(base**2)))%base);
   else y=(x%base+ds[0])%base+base*((Math.floor(x/base)%base+ds[1])%base)+base**2*((Math.floor(x/base**2)+ds[2])%base);
   if(y>=cap){w={x,y};break;}}
  assert(w,'unexpected closure');bad.push({translation:d,witness:w});}
 return {base,cap,nonzero_actions:bad.length,all_leave_allowed_set:true,first_witness:bad[0]};}
function latch(k,w,root=false){let D=k.deck.slice(),B=D.slice(),out=[],U=M.actions(k);for(const a of w){out.push(D[a]);if(root){D=a===0?k.deck.slice():U[0][a].map(x=>D[x]);}else{D=U[0][a].map(x=>D[x]);if(a===0)B=D.slice();else if(a===1)D=B.slice();}}return out;}
function doubleWitness(fn,A,max){for(const w of M.words(A,max)){let s=fn(w);for(let t=1;t<s.length;t++)if(s[t]===s[t-1])return {word:w,outputs:s,index:t};}return null;}
function blockWitness(k,id){const ps=M.words(2,4),ws=M.words(2,8).filter(w=>w.length===8);let tests=0;
 for(const p of ps)for(const q of ps)for(const w of ws){let a=M.codec(k,M.transform([...p,...w],id)).out.slice(p.length+2),b=M.codec(k,M.transform([...q,...w],id)).out.slice(q.length+2);tests++;if(!M.mapping(a,b))return {p,q,common:w,settling_tested:2,left:a,right:b,cases_to_witness:tests};}
 return null;}
function catalogue(){let out=[];
 for(const n of[7,11]){let k=M.key('PAIR_CAGE',n,3,710010100+n),U=M.actions(k);let tree=0,gauge=0,V=Array.from({length:3},(_,h)=>M.ids(n).map(x=>(x+h)%n));
  for(const w of M.words(3,6)){
   // Checkpoint traversal is literal restore/replay from the saved common prefix.
   for(let split=0;split<=w.length;split++){let state=M.codec(k,w.slice(0,split));assert(same(M.codec(k,w.slice(split),false,state).out,M.codec(k,w).out.slice(split)),'restore replay');tree++;}
   let E=k.deck.slice(),D=E.slice(),h=0,aout=[],bout=[];
   for(const a of w){aout.push(E[a]);let vi=M.inv(V[h]);bout.push(D[vi[a]]);D=M.compose(D,M.compose(vi,M.compose(U[0][a],V[a])));E=M.compose(E,U[0][a]);h=a;}
   assert(same(aout,bout),'gauge');gauge+=w.length;
  }
  out.push({N:n,checkpoint_tree_equivalence_checks:tree,gauge_characters:gauge,checkpoint_latch_double:doubleWitness(w=>latch(k,w),3,5),checkpoint_root_double:doubleWitness(w=>latch(k,w,true),3,3),blocks:Object.fromEntries(['BLOCK3_REVERSE','BLOCK5_ZIGZAG','BLOCK3_OVERLAP'].map(id=>[id,blockWitness(M.key('PAIR_CAGE',n,2,710010000+n),id)]))});
 }
 return {prime_toys:out,digit_checks:[closure(3,7),closure(3,11),closure(3,7,true),closure(3,11,true),closure(5,83),closure(5,83,true)],digit_mod83_identity:'Packing then modular addition is exactly the cyclic wheel; no independent-digit hypothesis remains.'};}
function masks(){let out=[];for(const n of[7,11,83])for(const A of(n===83?[27,30]:[2]))for(const id of['PAIR_CAGE','PAIR_HINGE']){
 let k=M.key(id,n,A,710011000+n+A),words=M.words(2,4).filter(w=>w.length===4),counts=0,first=null,trials=0;
 for(const x of words)for(const y of words)for(const mid of words){let left=[...Array(24).fill(0),...x,...mid,...y,...Array(13).fill(0)],right=[...Array(24).fill(0),...x.map(a=>1-a),...mid,...y.map(a=>1-a),...Array(13).fill(0)];let a=M.codec(k,left).out,b=M.codec(k,right).out,target=Array(24).fill(true).concat(Array(4).fill(false),Array(4).fill(true),Array(4).fill(false),Array(13).fill(true));trials++;if(a.every((v,t)=>(v===b[t])===target[t])){counts++;if(!first)first={x,y,mid};}}
 out.push({id,N:n,A,trial:k.trial,source_analogue:'fixed zero24/zero13 with uniform binary4 fork/complement,common4,fork/complement',trials,exact_mask:counts,first_witness:first,probability_is_only_on_this_analogue:true,failure_is_not_impossibility:true});}
 return out;}
if(require.main===module){let out={status:'PASS',selected:selected(),catalogue:catalogue(),mask_report:masks()};fs.writeFileSync(process.argv[2],JSON.stringify(out,null,2)+'\n');process.stdout.write(JSON.stringify({status:out.status,selected:out.selected,catalogue:out.catalogue.prime_toys.map(x=>({N:x.N,blocks:x.blocks})),mask_report:out.mask_report.map(x=>({id:x.id,N:x.N,A:x.A,count:x.exact_mask}))})+'\n');}
module.exports={selected,closure,latch,doubleWitness,blockWitness};
