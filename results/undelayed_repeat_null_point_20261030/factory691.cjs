'use strict';
// Source/key factory transcribed from the pinned 661/644/632 factory closure.
// Only source/key/codec, canonical discovery and null samplers are used here.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const G=path.join(__dirname,'generated'),V=G+'/deps/vendor',O=V+'/results/marathon31_delayed_commit_20261030';
const F=require(G+'/deps/constructions599.cjs'),M=require(G+'/deps/machines599.cjs'),Core=require(O+'/core.cjs'),K=require(V+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs'),N=require(O+'/block_null.cjs'),C=require(O+'/detector.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i), L=[98,102,117,101,136,123,118,119,113],OPEN=[24,24,24,5,9,5,20,20,20],PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20];
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(seed){let x=seed>>>0;return {below(n){x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return Math.floor(((z^(z>>>14))>>>0)/4294967296*n);}};}
function rand(namespace,...tags){return rng(crypto.createHash('sha256').update(JSON.stringify([namespace,...tags])).digest().readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const sample=(x,n,r)=>shuffle(x,r).slice(0,n);
function normalize(text,lang){let s=text;let a=s.search(/\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n/i);if(a>=0)s=s.slice(a+s.slice(a).indexOf('\n')+1);let b=s.search(/\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG/i);if(b>=0)s=s.slice(0,b);return s.toUpperCase().replace(lang==='en'?/[^A-Z]+/g:/[^A-ZÄÖÅ]+/g,' ').trim();}
let books;
function load(){if(books)return books;const spec=JSON.parse(fs.readFileSync(V+'/results/fingerprint_catalogue_20261029/PROTOCOL.json'));books=spec.source.books.map(b=>{let raw=fs.readFileSync(G+'/public/'+b.path);if(crypto.createHash('sha256').update(raw).digest('hex')!==b.sha256)throw Error('book pin');return {...b,text:normalize(raw.toString('utf8'),b.language),alphabet:b.language==='en'?'ABCDEFGHIJKLMNOPQRSTUVWXYZ ':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '};});return books;}
function tree(){let pair=ids(9).map(()=>Array(9).fill(0)),z=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=PREFIX[z++];return pair;}
const pair=tree();
function branches(t){let seen=new Set(),out=[];for(let i=0;i<9;i++)if(!seen.has(i)){let parent=ids(9).filter(j=>j===i||pair[i][j]>=t);parent.forEach(j=>seen.add(j));let groups=[],done=new Set();for(const a of parent)if(!done.has(a)){let g=parent.filter(j=>j===a||pair[a][j]>t);g.forEach(j=>done.add(j));groups.push(g);}out.push({parent,groups});}return out;}
function baseSource(trial){let b=load()[trial%9],r=rng(202610292314+300000000+trial*107),A=b.alphabet.length,start=r.below(b.text.length-400),base=Array.from(b.text.slice(start,start+400),x=>b.alphabet.indexOf(x)),pt=L.map(n=>base.slice(0,n));
 for(let t=0;t<=24;t++)for(const {parent,groups} of branches(t)){if(groups.length>1){let letters=sample(ids(A),groups.length,r);groups.forEach((g,q)=>g.forEach(j=>pt[j][t]=letters[q]));}else if(parent.length>1){let v=pt[parent[0]][t];parent.forEach(j=>pt[j][t]=v);}}
 for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<pt[i].length;t++)if(r.below(100)<12){let a=r.below(A-1);if(a>=pt[i][t])a++;pt[i][t]=a;}
 return {pt,book:{id:b.book,language:b.language,start},alphabet:b.alphabet};}
function source(trial,namespace){let p=baseSource(trial),b=load()[trial%9],r=rng(202610290103+500000000+trial*137),rr=rng(202610290201+700000000+trial*151),originalL=24+r.below(17),source=r.below(b.text.length-originalL),n=Math.min(originalL,30),tokens=Array.from(b.text.slice(source,source+n),x=>b.alphabet.indexOf(x)),events=[];
 for(let i=0;i<9;i++){let on=r.below(1000000)<600000;if(on){let at=OPEN[i]+1+r.below(p.pt[i].length-OPEN[i]-originalL);if(![1,2].includes(i))events.push({body:i,at,tokens});}}
 [1,2].forEach((body,k)=>{let lo=OPEN[body]+1,hi=p.pt[body].length-n-[30,35][k],at=lo+rr.below(hi-lo+1);for(const pos of [at,at+[30,35][k]])events.push({body,at:pos,tokens});});
 let initial=p.pt.map(s=>s.slice());for(const e of events)initial[e.body].splice(e.at,n,...tokens);
 let er=rand(namespace,'source','TB3',trial),f=[];for(let t=0;t<=24;t++)for(const {parent,groups} of branches(t))if(groups.length>1)f.push({fork:t,parent,children:groups});
 for(let attempt=1;attempt<=100000;attempt++){let pt=initial.map(s=>s.slice());for(const x of f){let members=x.children[er.below(x.children.length)],at=x.fork+1,start=er.below(b.text.length-3+1),tok=Array.from(b.text.slice(start,start+3),x=>b.alphabet.indexOf(x));for(const i of members)pt[i].splice(at,3,...tok);}
  let lc=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){let k=0;while(k<Math.min(pt[i].length,pt[j].length)&&pt[i][k]===pt[j][k])k++;lc.push(k);}if(same(lc,PREFIX))return {pt,book:p.book,alphabet:p.alphabet};}
 throw Error('source structural cap');}
function baseKey(trial,A){const r=rng(202610290543+400000000+trial*109);let read=sample(ids(83),A,r),out=shuffle(ids(83).filter(x=>!read.includes(x)),r),rr=shuffle(read,r),gaps=sample(ids(out.length),A,r),ins=new Map(gaps.map((x,i)=>[x,rr[i]])),cy=[];out.forEach((x,i)=>{cy.push(x);if(ins.has(i))cy.push(ins.get(i));});let S=[];cy.forEach((x,i)=>S[x]=cy[(i+1)%83]);let deck=shuffle(ids(83),r);
 for(let a=0;a<A;a++){r.below(100);let T;do{T=ids(83);let p=sample(ids(83),2,r);[T[p[0]],T[p[1]]]=[T[p[1]],T[p[0]]];}while(read.some(p=>S[T[p]]===read[a]));}
 for(let a=0;a<A;a++){let T;do{T=ids(83);for(let j=0;j<16;j++){let x=r.below(83),y=r.below(82);if(y>=x)y++;[T[x],T[y]]=[T[y],T[x]];}}while(read.some(p=>S[T[p]]===read[a]));}
 return {read,deck,S};}
function tcKey(trial,A){let b=baseKey(trial,A),r=rand(109000000,'key',16,3,trial),read=b.read.slice(),regionF=read.concat(shuffle(ids(83).filter(x=>!read.includes(x)),r).slice(0,41-A)),fset=new Set(regionF),regionN=ids(83).filter(x=>!fset.has(x)),favorites=shuffle(ids(83),r).slice(0,41),favs=new Set(favorites),deck=[];
 shuffle(regionF,r).forEach((p,i)=>deck[p]=favorites[i]);shuffle(regionN,r).forEach((p,i)=>deck[p]=ids(83).filter(x=>!favs.has(x))[i]);let S=ids(83),sf=shuffle(regionF,r),sn=shuffle(regionN,r);regionF.forEach((p,i)=>S[p]=sf[i]);regionN.forEach((p,i)=>S[p]=sn[i]);let xf=shuffle(regionF,r),xn=shuffle(regionN,r),shuffleCross=[];
 for(let i=0;i<41;i++)if(r.below(1e9)/1e9<.015673386){[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];shuffleCross.push([xf[i],xn[i]]);}
 let actions=[],pairs=[],attempts=[];for(let a=0;a<A;a++){let T,ps,n=0;do{if(++n>10000)throw Error('key cap');T=ids(83);ps=[];for(let j=0;j<16;j++){let x=r.below(83),cross=r.below(1e9)/1e9<.015673386,region=fset.has(x)?(cross?regionN:regionF):(cross?regionF:regionN),ys=region.filter(y=>y!==x),y=ys[r.below(ys.length)];ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}}while(read.some(p=>S[T[p]]===read[a]));actions.push(T.map(p=>S[p]));pairs.push(ps);attempts.push(n);}
 return {family:'near_class',declared_family:'two_class_fixed',deck,read,S,actions,pairs,attempts,favorites,regionF,regionN,shuffleCross,trial,m:16,c:.015673386,guard_universally_inactive:true};}
function key(id,core,A,t,namespace){if(id==='K0'){let k=K.key('K0',core,t);return {...k,id,kind:'K0',tape:'K0',d:0,guard:true,spare:F.ids(83).find(p=>!k.read.includes(p)),output_class_F:k.regionF.map(p=>k.deck[p])};}
 let k=F.make('SND',0,A,t,83,core.deck.slice()),orders=k.tapes.map((ps,a)=>{let x=F.shuffle(ps.slice(0,20),rand(namespace,'rail-order',t,a,0)),y=F.shuffle(ps.slice(20),rand(namespace,'rail-order',t,a,1)),out=[],nx=0,ny=0;for(let j=1;j<=41;j++){let isX=Math.round(20*j/41)>Math.round(20*(j-1)/41);out.push(isX?x[nx++]:y[ny++]);}return out;});k.tapes=orders.map(ps=>ps.slice(0,8));k.actions=k.tapes.map(ps=>{let z=F.ids(83);for(const[x,y] of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(p=>k.S[p]);});return {...k,id,dose:8,pair_orders:orders};}
function base(trial,namespace){let src=source(trial,namespace),raw=tcKey(trial,src.alphabet.length),core=Core.key('RA12',raw,trial);return {src,core};}
function packet(id,trial,namespace,stage){let {src,core}=base(trial,namespace);let k=key(id,core,src.alphabet.length,trial,namespace),enc=src.pt.map(p=>M.codec(k,p)),S=enc.map(x=>x.out);return {id,trial,stage,control:false,key:k,output_class_F:k.output_class_F,pt:src.pt,S,H:C.detect(S).H,source_hash:hash(src.pt),key_hash:hash(k),book:src.book,language:trial%9<3?'en':'fi',guards:enc.reduce((s,x)=>s+x.guards,0),selected_guards:enc.reduce((s,x)=>s+x.selected_guards,0)};}
module.exports={base,packet,key,source,tcKey,N,C,M};
