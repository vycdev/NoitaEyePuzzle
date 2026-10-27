// Fresh supplied-key simulations; frozen historical functions are read-only.
'use strict';
const fs=require('fs'),path=require('path');
const R=require('./related_text_models_20261025.cjs'),N=require('./near_class_hybrid_20261025.cjs'),I=require('./related_text_models_isomorph_20261025.cjs'),Net=require('./near_class_hybrid_network_20261025.cjs');
const ROOT=R.ROOT,OUT=path.join(ROOT,'results/family_discrimination_20261027'),GEN=path.join(OUT,'generated');
const MAIN='C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle';
const {ids,shuffle,sample,assert,eq,A}=R;
const FAMS=[...['generic','cycle83'].flatMap(s=>['swap1','swap2','swap3','cycle3','cycle4','cut'].flatMap(t=>[50,100].map(a=>`${s}_${t}_${a}`))),...['shared_1','shared_2','shared_3','shared_5','full_xgak','in_faro','cuts_swaps','recency_broad','recency_far','recency_pools','finite_gap','finite_local','seeded_deck'],...['generic_anchor_site','cycle83_anchor_site','generic_anchor_card','cycle83_anchor_card']];
let corp;
function corpora(){if(corp)return corp;const original=fs.readFileSync,redirect=new Map(['en','fi'].map(l=>[path.normalize(path.join(ROOT,`results/anomaly_scan_20261025/generated/CORPUS_${l}.json`)),path.join(MAIN,`results/anomaly_scan_20261025/generated/CORPUS_${l}.json`)]));
 for(const [p,q] of redirect)redirect.set(p,q.replace('anomaly_scan_20261025','near_class_replication_20261025'));
 fs.readFileSync=function(p,...args){return original.call(fs,redirect.get(path.normalize(String(p)))||p,...args);};try{corp=R.corpora();}finally{fs.readFileSync=original;}return corp;}
function cyclebase(n,r){let read=sample(ids(83),n,r),out=shuffle(ids(83).filter(x=>!read.includes(x)),r),rr=shuffle(read,r),gaps=sample(ids(out.length),n,r),insert=new Map(gaps.map((x,i)=>[x,rr[i]])),cy=[];out.forEach((x,i)=>{cy.push(x);if(insert.has(i))cy.push(insert.get(i));});let S=[];cy.forEach((x,i)=>S[x]=cy[(i+1)%83]);return {family:'shared_class',read,deck:shuffle(ids(83),r),classes:new Array(n).fill(0),shuffles:[S]};}
function key(f,n,r,c){
 if(!f.startsWith('generic_')&&!f.startsWith('cycle83_'))return R.key(f,n,r,c);
 const [mode,kind,active]=f.split('_'),base=mode==='generic'?R.key('shared_1',n,r,c):cyclebase(n,r),S=base.shuffles[0],Q=ids(83).map(p=>S.indexOf(p));
 if(kind==='anchor'){
  const outside=ids(83).filter(p=>!base.read.includes(p));
  const target=f.endsWith('_site')?base.read.map(p=>sample(outside.filter(x=>x!==Q[p]),1,r)[0]):ids(83).map(()=>sample(outside.filter(x=>!base.read.map(p=>Q[p]).includes(x)),1,r)[0]);
  return {family:'anchor',variant:f.endsWith('_site')?'site':'card',declared_family:f,deck:base.deck,read:base.read,S,Q,target};
 }
 let actions=[],enabled=[],perturbations=[];
 for(let a=0;a<n;a++){let on=r.below(100)<+active,T,desc,attempt=0;do{assert(++attempt<10000);T=ids(83);desc=[];
  if(on&&kind.startsWith('swap')){const p=sample(ids(83),2*+kind.slice(4),r);for(let j=0;j<p.length;j+=2){[T[p[j]],T[p[j+1]]]=[T[p[j+1]],T[p[j]]];desc.push(p.slice(j,j+2));}}
  else if(on&&kind.startsWith('cycle')){let p=sample(ids(83),+kind.slice(5),r);p.forEach((x,j)=>T[x]=p[(j+1)%p.length]);desc=p;}
  else if(on&&kind==='cut'){let q=1+r.below(82);T=T.map(p=>(p+q)%83);desc=q;}
 }while(base.read.some(p=>S[T[p]]===base.read[a]));actions.push(T.map(p=>S[p]));enabled.push(on);perturbations.push(desc);}
 return {family:'near_class',declared_family:f,deck:base.deck,read:base.read,S,actions,enabled,perturbations};
}
function encode(k,pt){if(k.family!=='anchor')return N.encode(k,pt);let d=k.deck.slice(),out=[];for(let a of pt){let v=d[k.read[a]];out.push(v);d=k.S.map(p=>d[p]);let x=k.Q[k.read[a]],y=k.target[k.variant==='site'?a:v];[d[x],d[y]]=[d[y],d[x]];}return out;}
function decode(k,ct){if(k.family!=='anchor')return N.decode(k,ct);let d=k.deck.slice(),out=[];for(let v of ct){let a=k.read.findIndex(p=>d[p]===v);assert(a>=0);out.push(a);d=k.S.map(p=>d[p]);let x=k.Q[k.read[a]],y=k.target[k.variant==='site'?a:v];[d[x],d[y]]=[d[y],d[x]];}return out;}
function source(t){const c=corpora()[t%2?'fi':'en'],cell=R.cells()[25];return {c,p:R.source(c,cell,A.rng(202610271928+100000000+t*107))};}
function run(f,count,control=false){let fi=FAMS.indexOf(f);assert(fi>=0);let b=Buffer.alloc(count*596*8),m=Buffer.alloc(count*510),cts=[],oracles=[],start=Date.now();for(let t=0;t<count;t++){
 let {c,p}=source(control?100000+t:t),k=key(f,c.alphabet.length,A.rng(202610271928+200000000+fi*900001+(control?100000+t:t)*109),c),ct=p.plaintext.map(x=>encode(k,x));
 eq(ct.flatMap((x,i)=>ct.slice(i+1).map(y=>R.lcp(x,y))),R.PREFIX);assert(ct.every(x=>x.every((v,j)=>!j||v!==x[j-1])),'doubles '+f);
 let hits=I.scan(ct),e=N.extras(ct),v=[...e.values,...Net.measure(ct,hits).values];assert(v.length===596);
 v.forEach((x,j)=>b.writeDoubleLE(x,(t*596+j)*8));e.masks.forEach((x,j)=>m[t*510+j]=x);cts.push(ct);
 if(t<2){ct.forEach((x,i)=>eq(decode(k,x),p.plaintext[i]));oracles.push({family:f,trial:t,language:t%2?'fi':'en',key:k,plaintext:p.plaintext,ciphertext:ct,values:v,masks:e.masks});}
 if(t%64===0)console.log(JSON.stringify({family:f,t,count,elapsed_s:(Date.now()-start)/1000}));
 }
 let prefix=(control?'control_':'')+f;fs.writeFileSync(path.join(GEN,prefix+'.f64'),b,{flag:'wx'});fs.writeFileSync(path.join(GEN,prefix+'.u8'),m,{flag:'wx'});fs.writeFileSync(path.join(GEN,prefix+'_packets.json'),JSON.stringify(cts),{flag:'wx'});fs.writeFileSync(path.join(GEN,prefix+'_oracles.json'),JSON.stringify(oracles),{flag:'wx'});console.log(JSON.stringify({family:f,status:'COMPLETE',count,elapsed_s:(Date.now()-start)/1000}));}
module.exports={FAMS,key,encode,decode,source};
if(require.main===module)run(process.argv[2],+process.argv[3],process.argv[4]==='control');
