'use strict';
// Step124: fixed, letter-only actions; every fresh stream is namespace124.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT='/Users/vycdev/code/NoitaEyePuzzle-lane4',seen=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(/\/scratch\/|\/data\/derived\/messages\.json|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(s))throw Error('forbidden '+s);seen.add(s);}return original.call(this,p,...args);};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const B=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/b_decomposition_20261029.cjs'),Books=require(ROOT+'/scripts/repetition_structure_20261029.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([Number(process.env.STEP135_NAMESPACE || 135000000),...tags])).digest().readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const coin=(r,p)=>r.below(1000000000)/1000000000<p;
function layout(q,A,r){
 const base=K.makeKey(16,A,q.trial),read=base.read.slice(),F=read.concat(shuffle(ids(83).filter(x=>!read.includes(x)),r).slice(0,41-A)),fset=new Set(F),N=ids(83).filter(x=>!fset.has(x)),favorites=shuffle(ids(83),r).slice(0,41),fav=new Set(favorites),deck=[];
 shuffle(F,r).forEach((p,i)=>deck[p]=favorites[i]);shuffle(N,r).forEach((p,i)=>deck[p]=ids(83).filter(x=>!fav.has(x))[i]);
 return {base,read,F,N,favorites,deck};
}
function tc(q,A){
 const r=rand('TC-key',q.trial),z=layout(q,A,r),{read,F,N}=z,fset=new Set(F),S=ids(83),sf=shuffle(F,r),sn=shuffle(N,r);F.forEach((p,i)=>S[p]=sf[i]);N.forEach((p,i)=>S[p]=sn[i]);
 const xf=shuffle(F,r),xn=shuffle(N,r);for(let i=0;i<41;i++)if(coin(r,.015673386))[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];
 const actions=[],attempts=[];
 for(let a=0;a<A;a++){let T,n=0;do{R.assert(++n<=10000,'TC legality cap');T=ids(83);for(let j=0;j<16;j++){const x=r.below(83),cross=coin(r,.015673386),region=fset.has(x)?(cross?N:F):(cross?F:N),ys=region.filter(y=>y!==x),y=ys[r.below(ys.length)];[T[x],T[y]]=[T[y],T[x]];}}while(read.some(p=>S[T[p]]===read[a]));actions.push(T.map(p=>S[p]));attempts.push(n);}
 return {family:'near_class',declared_family:'TC-m16-L3',deck:z.deck,read,actions,S,favorites:z.favorites,regionF:F,regionN:N,attempts};
}
const OWN=require('./factory.cjs');
function makeKey(q,A){if(q.id==='TC')return tc(q,A);if(q.id==='O3')return OWN.factory(q,A,Number(process.env.STEP135_NAMESPACE));throw Error('unexpected family');}
function codec(k,input,decode=false){let deck=k.deck.slice();const out=[];for(const v of input){const a=decode?k.read.findIndex(p=>deck[p]===v):v;R.assert(a>=0&&a<k.read.length,'decode');out.push(decode?a:deck[k.read[a]]);deck=k.actions[a].map(p=>deck[p]);}return out;}
function forks(){const pair=ids(9).map(()=>Array(9).fill(0));let z=0,out=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[z++];for(let t=0;t<=24;t++){const done=new Set();for(let i=0;i<9;i++)if(!done.has(i)){const parent=ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>done.add(j));const children=[],used=new Set();for(const j of parent)if(!used.has(j)){const g=parent.filter(h=>h===j||pair[j][h]>t);g.forEach(h=>used.add(h));children.push(g);}if(children.length>1)out.push({fork:t,parent,children});}}return out;}
const tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));
function positive(source,trial){
 const r=rand('positive-BE3',trial),book=Books.load()[trial%9];
 for(let attempt=1;attempt<=10000;attempt++){const pt=source.pt.map(s=>s.slice()),edits=[];for(const f of forks()){const members=f.children[r.below(f.children.length)],start=r.below(book.text.length-3+1),tokens=Array.from(book.text.slice(start,start+3),x=>book.alphabet.indexOf(x)),at=f.fork+1;for(const i of members)pt[i].splice(at,3,...tokens);edits.push({fork:f.fork,members,at,start,tokens});}if(JSON.stringify(tree(pt))===JSON.stringify(R.PREFIX))return {...source,pt,edits,structural_attempts:attempt};}throw Error('positive structural cap');
}
function packet(q){
 let p=Q.source(q.trial,'A'),basehash=sha(p.pt);if(q.id==='POS')p=positive(p,q.trial);const key=makeKey(q,p.alphabet.length),S=p.pt.map(input=>codec(key,input));
 S.forEach((s,i)=>R.eq(codec(key,s,true),p.pt[i]));R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(tree(S),R.PREFIX);R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 key.actions.forEach((U,a)=>R.assert(key.read.every(p=>U[p]!==key.read[a]),'universal no double'));
 return {...q,S,pt:p.pt,key,H:D.detect(S).canonical,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},key_hash:sha(key),source_hash:sha(p.pt),base_source_hash:basehash,book:p.book,language:q.trial%9<3?'en':'fi',edits:p.edits||[],structural_attempts:p.structural_attempts||1,roundtrip_characters:1027,doubles:0};
}
function main(){const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');for(let i=0;i<jobs.length;i++){R.assert(Date.now()/1000<+deadline,'deadline');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');}fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].sort()},null,2)+'\n');}
module.exports={makeKey,codec,packet,forks,fixture:OWN.fixture};if(require.main===module)main();
