// Synthetic-only catalogue encoder and frozen historical measurement adapter.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const R=require('./related_text_models_20261025.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
const M=require('./idea_marathon_5_20261028.cjs');
const F=require('./family_discrimination_20261027.cjs');
const C=require('./selection_matched_families_plants_20261028.cjs');
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'results/fingerprint_catalogue_20261029'),GEN=path.join(OUT,'generated');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const SEED=202610292314,OPEN=M.OPEN;
let books;
function loadBooks(){if(books)return books;books=read(path.join(OUT,'PROTOCOL.json')).source.books.map(b=>{
 const raw=fs.readFileSync(path.join(process.env.NOITA_DATA_ROOT||'/Users/vycdev/code/NoitaEyePuzzle',b.path));
 R.assert(sha(raw)===b.sha256,'book pin');
 return {...b,text:M.normalize(raw.toString('utf8'),b.language),alphabet:b.language==='en'?'ABCDEFGHIJKLMNOPQRSTUVWXYZ ':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '};
});return books;}
function source(trial,dose){
 const b=loadBooks()[trial%9],r=R.A.rng(SEED+300000000+trial*107),A=b.alphabet.length;
 const start=r.below(b.text.length-400),base=Array.from(b.text.slice(start,start+400),x=>b.alphabet.indexOf(x));
 const pt=R.LENGTHS.map(n=>base.slice(0,n)),pair=R.ids(9).map(()=>Array(9).fill(0));let k=0;
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
 // Exact same P2 manufactured-tree and 12% substitution algorithm as step60.
 for(let t=0;t<=24;t++){
  const seen=new Set();for(let i=0;i<9;i++)if(!seen.has(i)){
   const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>seen.add(j));
   const groups=[],done=new Set();for(let a of parent)if(!done.has(a)){
    const g=parent.filter(j=>j===a||pair[a][j]>t);g.forEach(j=>done.add(j));groups.push(g);
   }
   if(groups.length>1){const letters=R.sample(R.ids(A),groups.length,r);groups.forEach((g,q)=>g.forEach(j=>pt[j][t]=letters[q]));}
   else if(parent.length>1){const v=pt[parent[0]][t];parent.forEach(j=>pt[j][t]=v);}
  }
 }
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<pt[i].length;t++)if(r.below(100)<12){let a=r.below(A-1);if(a>=pt[i][t])a++;pt[i][t]=a;}
 // Repeated phrases are complete 30-character public-source chunks. Never resample
 // for detector outcomes. The high dose has four different offsets in every pair
 // of sufficiently long bodies, before any encryption or detector selection.
 const motif=base.slice(210,240),inserts=[];
 if(dose>0)for(let i=0;i<9;i++){
  const starts=dose===1?[30+(i%4)*7]:[26+(i%4)*3,62+((3*i)%4)*3];
  for(let t of starts)if(t+30<=pt[i].length){pt[i].splice(t,30,...motif);inserts.push([i,t]);}
 }
 R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {pt,c:{alphabet:b.alphabet},book:{id:b.book,language:b.language,start},inserts};
}
function cycle(r){const o=R.shuffle(R.ids(83),r),g=[];o.forEach((x,i)=>g[x]=o[(i+1)%83]);return g;}
const compose=(a,b)=>b.map(x=>a[x]);
function power(a,k){let g=R.ids(83);while(k-->0)g=compose(a,g);return g;}
function makeKey(cell,A,trial){
 const r=R.A.rng(SEED+400000000+cell.mechanical_index*900001+trial*109);
 if(cell.kind==='menu'){
  if(cell.law==='nonabelian_letter_permutations')return R.key('full_xgak',A,r,{alphabet:'x'.repeat(A)});
  const k=F.key(cell.law==='pure_rotation'?'cycle83_swap1_100':cell.law,A,r,{alphabet:'x'.repeat(A)});
  if(cell.law==='pure_rotation')k.actions=k.read.map(()=>k.S.slice());return k;
 }
 const labels=R.shuffle(R.ids(83),r);let charts;
 if(cell.kind==='U2'){const S=cycle(r),T=cycle(r);charts=[R.ids(83),S,T];}
 else if(cell.kind==='U4')charts=R.ids(3).map(()=>{let g=R.ids(83);for(let j=0;j<3;j++){const n=2+r.below(82);g=g.slice(0,n).reverse().concat(g.slice(n));}return g;});
 else charts=R.ids(3).map(()=>R.shuffle(R.ids(83),r));
 return {context:true,kind:cell.kind,param:cell.param,charts,labels,A};
}
function contextCodec(k,input,decode=false){
 let out=[],prev=-1,word=0,hash=0,history=[],t=0;
 for(let value of input){
  let chart;
  if(k.kind==='U1'){const q=history.reduce((s,x)=>s+x,0)%3;chart=k.charts[q];}
  else if(k.kind==='U2'){
   const [p,q]=k.param;chart=compose(power(k.charts[2],Math.floor(word/p)%q),power(k.charts[1],word%p));
  }else chart=k.charts[Math.floor(t/k.param)%3];
  // Same injective exclusion construction at every state: rotate each chart by
  // the total nonspace-token count, apply a common random output labelling, remove prev.
  const phase=t-word; // deterministic counter, shared by encode and decode
  const pool=R.ids(83).map(j=>k.labels[chart[(j+phase)%83]]).filter(x=>x!==prev);
  const a=decode?pool.slice(0,k.A).indexOf(value):value;
  R.assert(a>=0&&a<k.A,'context ciphertext membership');const y=pool[a];
  out.push(decode?a:y);prev=y;t++;
  if(a===k.A-1){if(k.kind==='U1'){history.push(hash%3);if(history.length>k.param)history.shift();}hash=0;word++;}
  else hash=(hash+a+1)%3;
 }
 return out;
}
function union(H){
 const par=R.ids(83),root=x=>{while(par[x]!==x){par[x]=par[par[x]];x=par[x];}return x;};
 for(let h of H)for(let [x,y]of h.arrows)par[root(x)]=root(y);
 const sizes=new Map();for(let x=0;x<83;x++){const a=root(x);sizes.set(a,(sizes.get(a)||0)+1);}
 return [...sizes.values()].sort((a,b)=>b-a);
}
function largestPair(H){const a=new Map();for(let h of H){const s=h.i+','+h.j;if(!a.has(s))a.set(s,new Set());a.get(s).add(h.offset);}
 const order=[...a].filter(x=>x[1].size>=2).sort((x,y)=>y[1].size-x[1].size||x[0].localeCompare(y[0]));return order.length?order[0][0]:null;}
function gapProfile(S,H){
 // Exact repeated-label gaps within detector passages, duplicate physical
 // position links collapsed. Bins are fixed in PROTOCOL, all label-invariant.
 const seen=new Set(),bins=Array(6).fill(0),bounds=[1,4,8,16,32,Infinity];
 for(let h of H)for(let i of [h.i,h.j]){
  const a=i===h.i?h.start:h.other_start,b=i===h.i?h.end:h.other_end;
  for(let t=a;t<b;t++)for(let u=t+1;u<b;u++)if(S[i][t]===S[i][u]){
   const key=i+','+t+','+u;if(seen.has(key))continue;seen.add(key);bins[bounds.findIndex(x=>u-t<=x)]++;
  }
 }return bins;
}
function fingerprint(S,H){
 const v=M.allStats(S,H),pair=largestPair(H),cluster=H.filter(h=>h.i+','+h.j===pair);
 const comm=C.rotation(cluster)[3];
 return {F1:v.s1.total,F2:v.s1.extra,F3:v.s1.max_offsets,F4:v.g.timed_closures,F5:v.r.R4,F6:v.g.off_time_agreements,
  F7:union(H),F8:comm>0,F9:null,F10:gapProfile(S,H),off_overlap_failures:v.g.off_time_failures,
  largest_pair:pair,F9_status:'DEFERRED_TO_POST_PILOT_EXACT_SECONDARY_PASS'};
}
function packet(cell,trial){
 const p=source(trial,cell.dose),k=makeKey(cell,p.c.alphabet.length,trial);
 const S=p.pt.map(s=>k.context?contextCodec(k,s):F.encode(k,s));
 S.forEach((s,j)=>R.eq(k.context?contextCodec(k,s,true):F.decode(k,s),p.pt[j]));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'adjacent repeat');
 const H=D.detect(S).canonical;return {p,k,S,H,v:fingerprint(S,H)};
}
function run(cellId,split,n){
 const P=read(path.join(OUT,'PROTOCOL.json')),freeze=read(path.join(OUT,'FREEZE.json'));
 R.assert(sha(fs.readFileSync(path.join(OUT,'PROTOCOL.json')))===freeze.protocol.sha256,'protocol freeze');
 for(let p of freeze.code)R.assert(sha(fs.readFileSync(path.join(ROOT,p.path)))===p.sha256,'implementation freeze '+p.path);
 const cell=P.cells.find(x=>x.id===cellId);R.assert(cell,'cell');
 const fd=fs.openSync(path.join(GEN,split+'_'+cellId+'.jsonl'),'wx'),offset={pilot:0,main:100000,validation:200000}[split];
 for(let j=0;j<n;j++){
  const trial=offset+j,x=packet(cell,trial);
  fs.writeSync(fd,JSON.stringify({cell:cell.id,trial,book:x.p.book,v:x.v})+'\n');
  if(j<2)fs.writeFileSync(path.join(GEN,split+'_'+cellId+'_'+j+'_AUDIT.json'),JSON.stringify(x)+'\n',{flag:'wx'});
  if(j%16===0)console.log(JSON.stringify({cell:cell.id,split,j,n,utc:new Date().toISOString()}));
 }fs.closeSync(fd);
}
module.exports={source,makeKey,contextCodec,packet,fingerprint,gapProfile,union,largestPair};
if(require.main===module)run(process.argv[2],process.argv[3],+process.argv[4]);
