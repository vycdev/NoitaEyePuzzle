'use strict';
// Exact step109 TC factory with a fresh namespace; no detector/target imports.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),OUT=__dirname,reads=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const q=path.resolve(p);
 if(/\/scratch\/|\/data\/derived\/|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(q))throw Error('forbidden '+q);
 reads.add(q);
}return original.call(this,p,...args);};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const B=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([123000000,...tags])).digest().readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function makeKey(q,A){
 const r=rand('key',q.m,q.level,q.trial),base=K.makeKey(q.m,A,q.trial),read=base.read.slice();
 const regionF=read.concat(shuffle(ids(83).filter(x=>!read.includes(x)),r).slice(0,41-A)),fset=new Set(regionF),regionN=ids(83).filter(x=>!fset.has(x));
 const favorites=shuffle(ids(83),r).slice(0,41),favs=new Set(favorites),deck=[];
 shuffle(regionF,r).forEach((p,i)=>deck[p]=favorites[i]);shuffle(regionN,r).forEach((p,i)=>deck[p]=ids(83).filter(x=>!favs.has(x))[i]);
 if(q.level===0)return {...base,deck,favorites,regionF,regionN,trial:q.trial,m:q.m,c:'uniform'};
 const S=ids(83),sf=shuffle(regionF,r),sn=shuffle(regionN,r);
 regionF.forEach((p,i)=>S[p]=sf[i]);regionN.forEach((p,i)=>S[p]=sn[i]);
 const xf=shuffle(regionF,r),xn=shuffle(regionN,r),shuffleCross=[];
 for(let i=0;i<41;i++)if(r.below(1000000000)/1000000000<q.c){[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];shuffleCross.push([xf[i],xn[i]]);}
 const actions=[],pairs=[],attempts=[];
 for(let a=0;a<A;a++){
  let T,ps,n=0;
  do{
   R.assert(++n<=10000,'fixed key rejection cap');T=ids(83);ps=[];
   for(let j=0;j<q.m;j++){
    const x=r.below(83),cross=r.below(1000000000)/1000000000<q.c,region=fset.has(x)?(cross?regionN:regionF):(cross?regionF:regionN),ys=region.filter(y=>y!==x),y=ys[r.below(ys.length)];
    ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];
   }
  }while(read.some(p=>S[T[p]]===read[a]));
  const U=T.map(p=>S[p]);R.eq(U.slice().sort((a,b)=>a-b),ids(83));actions.push(U);pairs.push(ps);attempts.push(n);
 }
 return {deck,read,S,actions,pairs,attempts,favorites,regionF,regionN,shuffleCross,trial:q.trial,m:q.m,c:q.c};
}
function encode(k,pt){let d=k.deck.slice();const ct=[];for(const a of pt){ct.push(d[k.read[a]]);d=k.actions[a].map(p=>d[p]);}return ct;}
function save(p,x){fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,JSON.stringify(x)+'\n',{flag:'wx'});}
function main(){
 const jobs=JSON.parse(fs.readFileSync(process.argv[2]));
 for(const q of jobs){
  const p=Q.source(q.trial,'A'),k=makeKey(q,p.alphabet.length),book=B.load()[q.trial%9];
  const hr=rand('heldout',q.trial),at=hr.below(book.text.length-256),held_pt=Array.from(book.text.slice(at,at+256),x=>book.alphabet.indexOf(x));
  const known=p.pt.map(pt=>({pt,ct:encode(k,pt)}));
  R.eq(known.map(b=>b.pt.length),R.LENGTHS);R.eq(known.flatMap((b,i)=>known.slice(i+1).map(c=>R.lcp(b.ct,c.ct))),R.PREFIX);
  R.assert(known.every(b=>b.ct.every((c,t)=>!t||c!==b.ct[t-1])),'double');
  const key={D:k.deck,r:k.read,U:k.actions,S:k.S,pairs:k.pairs,regionF:k.regionF};
  save(OUT+'/generated/evaluator/'+q.id+'.json',{key,held_pt,held_ct:encode(k,held_pt),held_at:at});
  const packet={id:q.id,N:83,A:p.alphabet.length,m:q.m,cell:q.cell,trial:q.trial,book:p.book,alphabet:p.alphabet,known:q.stage==='pilot'?known.slice(0,3):known};
  save(OUT+'/generated/solver_worktree/'+q.id+'.packet.json',packet);
  if(q.null){
   const nr=rand('null',q.trial),nullknown=packet.known.map(b=>({pt:shuffle(b.pt,nr),ct:b.ct}));
   save(OUT+'/generated/solver_worktree/'+q.id+'.null.packet.json',{...packet,id:q.id+'.null',known:nullknown});
  }
 }
 save(OUT+'/generated/GENERATOR_IO.json',{files:[...reads].sort()});
 console.log(JSON.stringify({generated:jobs.length}));
}
if(require.main===module)main();
module.exports={makeKey,encode};
