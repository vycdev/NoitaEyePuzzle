'use strict';
// Step103: new return statistic and source wrapper; historical modules are unedited.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),OUT=__dirname,mode=process.argv[2];
const original=fs.readFileSync,seen=new Set();
fs.readFileSync=function(p,...a){
 if(typeof p==='string'){
  const s=path.resolve(p);
  if(s.includes('/scratch/')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json'))throw Error('forbidden input '+s);
  if(s.endsWith('/data/derived/messages.json')&&mode!=='eye')throw Error('Eye outside sole profile read');
  seen.add(s);
 }return original.call(this,p,...a);
};
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const Q=require(ROOT+'/scripts/post_divergence_returns_20261029.cjs');
const offsets=Array.from({length:13},(_,i)=>i-6),bins=[[1,4],[5,8],[9,16],[17,32],[33,64]];
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
const same=(x,y)=>JSON.stringify(x)===JSON.stringify(y);
function profile(S){
 const old=Q.score(S,['S2']),R64=Array.from({length:64},()=>Array(13).fill(0)),C64=R64.map(r=>r.slice());
 let drop=0;
 for(const p of old.rows){
  const n=Math.min(S[p.i].length,S[p.j].length);
  for(let k=1;k<=64;k++)for(let z=0;z<13;z++){
   const x=p.divergence+k,y=x+offsets[z];
   if(x<0||x>=n||y<0||y>=n)continue;
   C64[k-1][z]++;R64[k-1][z]+=S[p.i][x]===S[p.j][y];
  }
  if(p.i!==0||p.j!==1)drop+=p.count;
 }
 const agg=(a,l,h)=>offsets.map((_,z)=>a.slice(l-1,h).reduce((s,r)=>s+r[z],0));
 const columns=agg(R64,1,32),rb=bins.map(([l,h])=>agg(R64,l,h)),cb=bins.map(([l,h])=>agg(C64,l,h));
 R.eq(columns[6],old.S2); // Binding identity; no fitted quantities.
 const off=columns.filter((_,z)=>z!==6),max=Math.max(...off);
 return {R:R64,comparisons:C64,bin_returns:rb,bin_comparisons:cb,primary_columns:columns,
  N6:off.reduce((a,b)=>a+b,0),N3:columns.reduce((s,v,z)=>s+(Math.abs(offsets[z])>=1&&Math.abs(offsets[z])<=3?v:0),0),
  max_off_diagonal:max,max_offsets:offsets.filter((d,z)=>d!==0&&columns[z]===max),
  S2:old.S2,drop_E1W1:drop,eligible_pairs:old.rows.length,
  lag_shares:rb.map(r=>old.S2?r[6]/old.S2:null),early_share:old.S2?(rb[0][6]+rb[1][6])/old.S2:null};
}
let Base,W,K,C,Books;
function synthetic(){
 if(Base)return;
 Base=require(ROOT+'/results/c6_cause_20261029/worker.cjs');
 W=require(ROOT+'/scripts/mixing_dial_confirmation_20261029.cjs');
 K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
 C=require(ROOT+'/scripts/card_redteam_20261029.cjs');
 Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
}
function forks(){
 const pair=R.ids(9).map(()=>Array(9).fill(0));let k=0,out=[];
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
 for(let t=0;t<=24;t++){
  const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){
   const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>done.add(j));
   const children=[],used=new Set();for(const j of parent)if(!used.has(j)){
    const g=parent.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>used.add(h));children.push(g);
   }if(children.length>1)out.push({fork:t,parent,children});
  }
 }return out;
}
function shifted(q){
 synthetic();
 const base=Base.packet({...q,arm:'A0'}),source=W.totalEye(q.trial,.6),book=Books.load()[q.trial%9],key=base.keys[0];
 const r=R.A.rng(103000000+q.trial*193),F=forks();let rejects={opening_tree:0,doubles:0},attempt=0;
 while(++attempt<=10000){
  const edits=F.map((f,index)=>{
   const members=f.children[r.below(f.children.length)],insert=r.below(2)===0,length=1+r.below(6),at=f.fork+1+r.below(9);
   const start=insert?r.below(book.text.length-length+1):null;
   const tokens=insert?Array.from(book.text.slice(start,start+length),x=>book.alphabet.indexOf(x)):[];
   return {...f,index,members,insert,length,at,start,tokens};
  });
  // Coordinates refer to the unedited A0 bodies. Descendant edits occur first.
  // Extend only the observation tail, then crop to the fixed nine lengths.
  const pt=source.pt.map((s,i)=>s.concat(Array.from(book.text.slice(source.book.start+s.length,source.book.start+s.length+64),x=>book.alphabet.indexOf(x))));
  for(const e of edits.slice().sort((a,b)=>b.at-a.at||b.index-a.index))for(const i of e.members)
   pt[i].splice(e.at,e.insert?0:e.length,...e.tokens);
  pt.forEach((s,i)=>s.splice(R.LENGTHS[i]));
  if(!same(tree(pt),R.PREFIX)){rejects.opening_tree++;continue;}
  const S=pt.map(s=>C.deckCodec(key,s));
  if(!same(tree(S),R.PREFIX)){rejects.opening_tree++;continue;}
  if(!S.every(s=>s.every((x,t)=>!t||x!==s[t-1]))){rejects.doubles++;continue;}
  S.forEach((s,i)=>R.eq(C.deckCodec(key,s,true),pt[i]));
  R.eq(pt.map(s=>s.length),R.LENGTHS);
  return {...q,S,pt,key,edits,structural_attempts:attempt,rejections:rejects,
   values:{...Base.measure(S),drop_E1W1:profile(S).drop_E1W1},profile:profile(S),
   baseline_events:source.events,baseline_source_hash:sha(source.pt),source_hash:sha(pt),key_hash:sha(key),
   book:source.book,language:base.language,roundtrip_characters:1027,doubles:0,opening_tree_exact:true};
 }throw Error('structural rejection cap; no replacement');
}
function io(dst,n){
 const files=[...seen].sort().map(p=>{const b=original.call(fs,p);return {path:p,bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};});
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files,packets:n})+'\n',{flag:'wx'});
}
function main(){
 const [,src,dst,deadline]=process.argv.slice(2);
 if(mode==='eye'){
  const raw=JSON.parse(fs.readFileSync(ROOT+'/data/derived/messages.json'));
  const S=R.NAMES.map(n=>raw.messages[n].values.slice(1)),p=profile(S);
  R.eq(p.S2,66);R.eq(p.drop_E1W1,48);
  fs.writeFileSync(dst,JSON.stringify({S,profile:p,Eye_reads:1})+'\n',{flag:'wx'});io(dst,1);return;
 }
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 if(mode==='measure')synthetic();
 for(let i=0;i<jobs.length;i++){
  R.assert(Date.now()/1000<+deadline,'deadline');const q=jobs[i];let z;
  if(mode==='batch')z=shifted(q);
  else if(mode==='measure'){
   const p=profile(q.S),values=Base.measure(q.S);
   if(q.expected_S2!==undefined)R.eq(p.S2,q.expected_S2);
   z={id:q.id,trial:q.trial,book:q.book,language:q.language,profile:p,values};
  }else throw Error('mode');
  fs.writeSync(fd,JSON.stringify(z)+'\n');
  if((i+1)%64===0)process.stderr.write(JSON.stringify({mode,done:i+1,total:jobs.length})+'\n');
 }fs.closeSync(fd);io(dst,jobs.length);
}
module.exports={profile,forks,shifted};if(require.main===module)main();
