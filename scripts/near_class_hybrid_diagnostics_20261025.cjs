// Supplemental, declared public null and exact key-free checks. No fitted key.
'use strict';
const N=require('./near_class_hybrid_20261025.cjs'),R=require('./related_text_models_20261025.cjs'),fs=require('fs'),path=require('path');
const {get,put,guard,GEN,SEED,FAMS,PAIRS,CP}=N,{ids,eq,assert}=R;
function nulls(){
 guard('structure-matched no-double trie null and relabel controls');let values=[],masks=[],checks=[],labelChecks=0;
 for(let t=0;t<256;t++){
  let {p}=N.source(N.CELLS[2],t,8),r=R.A.rng(SEED+800000000+t*131),root={children:new Map(),label:-1},ct=[];
  for(let pt of p.plaintext){let node=root,out=[];for(let a of pt){if(!node.children.has(a)){const banned=new Set([node.label,...[...node.children.values()].map(n=>n.label)]);let label;do{label=r.below(83);}while(banned.has(label));node.children.set(a,{label,children:new Map()});}node=node.children.get(a);out.push(node.label);}ct.push(out);}
  eq(ct.flatMap((s,i)=>ct.slice(i+1).map(x=>R.lcp(s,x))),R.PREFIX);assert(ct.every(s=>s.every((v,j)=>!j||v!==s[j-1])));
  const v=N.extras(ct);values.push(v.values);masks.push(v.masks);
  if(t<8){const perm=R.shuffle(ids(83),r),z=N.extras(ct.map(s=>s.map(x=>perm[x]))),schema=R.schema();
   for(let j=0;j<564;j++){if(j<532&&['residues','position','endpoints','drift'].includes(schema.group_names[schema.groups[j]]))continue;const name=schema.names[j]||'';if(/numeric|mean|position|parity|rank/.test(name))continue;assert(Math.abs(v.values[j]-z.values[j])<1e-8,'label invariant feature '+j);labelChecks++;}
   checks.push({ciphertexts:ct,features:v.values});
  }
 }
 put('generated/NULL_PACKETS.json',{values,masks,checks});put('NULL_CONTROLS.json',{status:'PASS',sets:256,label_invariance_cells:labelChecks,source:'Independent random no-double labels on exact natural opening trie; sibling labels distinct so no extra common prefix.',created_utc:new Date().toISOString()});console.log(JSON.stringify(get('NULL_CONTROLS.json')));
}
function eyeBounds(){
 guard('key-free observed mask support necessities under a single-edit premise');const raw=R.read(path.join(R.ROOT,'data/derived/messages.json')).messages,S=R.NAMES.map(n=>raw[n].values.slice(1)),rows=[];
 for(let [pi,[i,j]] of PAIRS.entries()){
  const cp=CP[pi],end=Math.min(S[i].length,S[j].length);let map=new Map(),rev=new Map(),conflict=null,moved=new Set(),first40=[];
  for(let t=cp+1;t<end;t++){
   const a=S[i][t],b=S[j][t];if((map.has(a)&&map.get(a)!==b)||(rev.has(b)&&rev.get(b)!==a)){if(conflict===null)conflict=t;}else{map.set(a,b);rev.set(b,a);}if(a!==b){moved.add(a);moved.add(b);}if(t<=cp+40)first40.push(+(a===b));
  }
  let runs=[],s=cp;while(s<end){let e=s+1,val=S[i][s]===S[j][s];while(e<end&&(S[i][e]===S[j][e])===val)e++;runs.push({equal:val,start:s,end:e,length:e-s});s=e;}
  rows.push({left:R.NAMES[i],right:R.NAMES[j],first_fork:cp,first_suffix_bijection_conflict:conflict,whole_suffix_single_edit_premise:conflict===null?'not contradicted':'contradicted for any fixed right-action encoder',distinct_moved_labels_necessary_if_no_conflict:moved.size,first40_equal:first40.reduce((a,b)=>a+b,0),first40_opportunities:first40.length,runs});
 }
 put('KEY_FREE_EYE_BOUNDS.json',{created_utc:new Date().toISOString(),rows,prediction:'After one unequal input and an identical following plaintext suffix, sigma=Dright o inverse(Dleft) is constant. Its moved-label support<=4k for k disjoint swaps per letter,<=2m for an m-cycle. Label mapping must be a consistent partial bijection. Invertible common actions never merge different complete states.',limit:'A failed single-edit premise does not reject multiple edits, indels, unknown read/reset/framing laws or the hybrid family. No Eye action/deck/letter is fitted.'});console.log(JSON.stringify(rows.map(({runs,...x})=>x)));
}
function identifiability(){
 guard('public slot-relabel ambiguity controls, zero recovery gate credit');let packets=0,messages=0,rows=[];
 for(let row of get('generated/CONTROL_ORACLES.json')){
  let k=row.key;if(k.family!=='near_class')continue;let r=R.A.rng(SEED+900000000+packets*137),pi;
  if(row.family.startsWith('cut')){let u=1+r.below(82),v=r.below(83);pi=ids(83).map(p=>(u*p+v)%83);}
  else pi=R.shuffle(ids(83),r);
  const inv=ids(83).map(p=>pi.indexOf(p)),conjugate=U=>inv.map(q=>pi[U[q]]),alt={...k,deck:inv.map(q=>k.deck[q]),read:k.read.map(p=>pi[p]),S:conjugate(k.S),actions:k.actions.map(conjugate)};
  const out=row.source.plaintext.map(p=>N.encode(alt,p));eq(out,row.ciphertext);assert(JSON.stringify(k.deck)!==JSON.stringify(alt.deck));
  if(row.family.startsWith('cut')){const invS=ids(83).map(p=>alt.S.indexOf(p));for(let U of alt.actions){const T=U.map(p=>invS[p]),q=T[0];assert(T.every((v,p)=>v===(p+q)%83));}}
  rows.push({family:row.family,language:row.language,outputs_equal:true,original_deck_differs:true});packets++;messages+=out.length;
 }
 put('IDENTIFIABILITY_CONTROLS.json',{status:'PASS',packets,messages,rows,claim:'For swap/cycle variants, arbitrary slot conjugation preserves the entire family and every plaintext/ciphertext under Dnew=D o pi^-1, rnew=pi(r), Snew=pi o S o pi^-1, Tnew=pi o T o pi^-1. The arbitrary original slot naming cannot be identified from ciphertext. For cut variants, affine slot maps pi(p)=u*p+v mod83 preserve numeric cuts and give at least6806 equivalent position names.',gate:'These are supplied-key equivalence controls, never recovery. The existing exact-original-key gate remains unchanged; equivalent/canonical keys cannot silently substitute. A future attempt needs explicit known conventions/anchors and must first satisfy the retained original gate.',created_utc:new Date().toISOString()});console.log(JSON.stringify({status:'PASS',packets,messages,original_key_gate_credit_or_change:0}));
}
function supportBounds(){
 guard('exact sparse-support thresholds on observed single-fork suffix premise');const d=R.read(path.join(R.ROOT,'data/derived/messages.json')).messages,S=R.NAMES.map(n=>d[n].values.slice(1));let rows=[];
 for(let [pi,[i,j]] of PAIRS.entries()){
  let map=new Map(),rev=new Map(),moved=new Set(),crossings={1:null,2:null,3:null},conflict=null,end=Math.min(S[i].length,S[j].length);
  for(let t=CP[pi]+1;t<end;t++){
   let a=S[i][t],b=S[j][t];if((map.has(a)&&map.get(a)!==b)||(rev.has(b)&&rev.get(b)!==a)){conflict=t;break;}
   map.set(a,b);rev.set(b,a);if(a!==b){moved.add(a);moved.add(b);}for(let k of [1,2,3])if(crossings[k]===null&&moved.size>4*k)crossings[k]=t;
  }
  rows.push({left:R.NAMES[i],right:R.NAMES[j],first_fork:CP[pi],first_support_bound_failure_by_k:crossings,first_bijection_conflict:conflict,moved_label_lower_bound_before_conflict:moved.size});
 }
 put('SPARSE_SUPPORT_EYE.json',{created_utc:new Date().toISOString(),rows,premise:'Exactly one aligned substitution at the first fork, then identical plaintext. After the changed action, every unequal label arrow forces both its endpoints into the moved support of constant sigma. Until the first bijection conflict this union is an exact minimum moved-support count for the partial permutation.',limit:'All six complete suffixes also fail the general bijection premise. These necessary bounds do not fit an Eye key or exclude multi-edit/indel hybrid sources.'});console.log(JSON.stringify(rows));
}
module.exports={};if(require.main===module)({nulls,eyeBounds,identifiability,supportBounds}[process.argv[2]])();
