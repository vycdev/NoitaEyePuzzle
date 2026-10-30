'use strict';
// Extract and run only pinned source/key factories; never import the producer detector or reducers.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const OUT=path.join(__dirname,'generated','regeneration');if(fs.existsSync(OUT))throw Error('regeneration destination must be empty');fs.mkdirSync(OUT);
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(seed){let x=seed>>>0;return {below(n){x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return Math.floor(((z^(z>>>14))>>>0)/4294967296*n)}}}
function shuffle(xs,r){const a=xs.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
const sample=(a,n,r)=>shuffle(a,r).slice(0,n),assert=(x,m)=>{if(!x)throw Error(m||'assert')},eq=(a,b)=>assert(JSON.stringify(a)===JSON.stringify(b),'neq');
function lcp(a,b){let i=0;while(i<Math.min(a.length,b.length)&&a[i]===b[i])i++;return i}
const R={ids,shuffle,sample,assert,eq,lcp,A:{rng},LENGTHS:[98,102,117,101,136,123,118,119,113],PREFIX:[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]};
const OPEN=[24,24,24,5,9,5,20,20,20],SEED=202610292314;
function extract(file,start,end){const s=fs.readFileSync(file,'utf8'),i=s.indexOf(start),j=s.indexOf(end,i);if(i<0||j<0)throw Error('missing function '+file+start);return s.slice(i,j)}
function bind(code,args,vals,returned){return Function(...args,code+'\nreturn '+returned+';')(...vals)}
function makeEnv(cohort){
 const base=path.join(__dirname,'..',cohort==='661'?'repeat_map_delay_tension_20261030':'repeat_map_repair_frontier_20261030');const V=base+'/reused611/vendor',scripts=V+'/scripts',old=V+'/results/marathon31_delayed_commit_20261030';
 const conf=JSON.parse(fs.readFileSync(V+'/results/fingerprint_catalogue_20261029/PROTOCOL.json'));
 const books=conf.source.books.map(b=>{const raw=fs.readFileSync(path.join('/Users/vycdev/code/NoitaEyePuzzle',b.path));assert(crypto.createHash('sha256').update(raw).digest('hex')===b.sha256,'book hash');let s=raw.toString('utf8'),a=s.search(/\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n/i);if(a>=0)s=s.slice(a+s.slice(a).indexOf('\n')+1);let z=s.search(/\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG/i);if(z>=0)s=s.slice(0,z);return {...b,text:s.toUpperCase().replace(b.language==='en'?/[^A-Z]+/g:/[^A-ZÄÖÅ]+/g,' ').trim(),alphabet:b.language==='en'?'ABCDEFGHIJKLMNOPQRSTUVWXYZ ':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '}});
 const loadBooks=()=>books;const source=bind(extract(scripts+'/fingerprint_catalogue_20261029.cjs','function source(trial,dose){','function cycle('),['R','SEED','OPEN','loadBooks'],[R,SEED,OPEN,loadBooks],'source');const P={source},B={load:()=>books};
 const totalEye=bind(extract(scripts+'/mixing_dial_confirmation_20261029.cjs','function totalEye(','function cipher('),['R','P','B','OPEN'],[R,P,B,OPEN],'totalEye');const Q={source:(t,a)=>{assert(a==='A');return totalEye(t,.6)}};
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),tree=S=>S.flatMap((s,i)=>S.slice(i+1).map(t=>lcp(s,t)));
 const rand=(...tags)=>rng(crypto.createHash('sha256').update(JSON.stringify([cohort==='661'?661000000:680000000,...tags])).digest().readUInt32LE(0));
 const sourcecode=extract(old+'/source.cjs','function forks(){','function packet(');const edited=bind(sourcecode,['Q','Books','R','rand','same','tree','sha'],[Q,B,R,rand,same,tree,sha],'editedSource');
 const cyclebase=bind(extract(scripts+'/family_discrimination_20261027.cjs','function cyclebase(','function encode('),['R','ids','shuffle','sample','assert'],[R,ids,shuffle,sample,assert],'{cyclebase,key}');const Fkey={key:cyclebase.key};
 const mk=bind(extract(scripts+'/mixing_dial_flatness_20261029.cjs','function makeKey(','function repeatMask('),['P','B','R','F'],[P,B,R,Fkey],'makeKey');const K={makeKey:mk};
 const rand109=(...tags)=>rng(crypto.createHash('sha256').update(JSON.stringify([109000000,...tags])).digest().readUInt32LE(0));
 const makeKey=bind(extract(old+'/tc109.cjs','function makeKey(','function codec('),['rand','K','ids','shuffle','R'],[rand109,K,ids,shuffle,R],'makeKey');
 let repair=null;
 if(cohort==='680'){const repaircode=fs.readFileSync(base+'/source680.cjs','utf8');repair=bind(repaircode.slice(repaircode.indexOf('function plan('),repaircode.indexOf('module.exports')),['P','B','OPEN'],[P,B,OPEN],'repair');}
 return {edited,makeKey,repair,Core:require(old+'/core.cjs'),K0:require(V+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs'),F:require(base+'/reused611/constructions599.cjs'),M:require(base+'/reused611/machines599.cjs')};
}
function armKey(env,cohort,id,core,A,t){
 const {F,K0}=env,ns=cohort==='661'?661000000:680000000;
 const rnd=(...tags)=>rng(crypto.createHash('sha256').update(JSON.stringify([ns,...tags])).digest().readUInt32LE(0));
 if(id.startsWith('R_')){
  const [,dose,delay]=id.split('_'),k=F.make('SND',+delay,A,t,83,core.deck.slice());
  const orders=k.tapes.map((ps,a)=>{let x=F.shuffle(ps.slice(0,20),rnd('rail-order',t,a,0)),y=F.shuffle(ps.slice(20),rnd('rail-order',t,a,1)),out=[],nx=0,ny=0;for(let j=1;j<=41;j++)out.push(Math.round(20*j/41)>Math.round(20*(j-1)/41)?x[nx++]:y[ny++]);return out});
  k.tapes=orders.map(ps=>ps.slice(0,+dose));k.actions=k.tapes.map(ps=>{let z=F.ids(83);for(const [x,y] of ps)[z[x],z[y]]=[z[y],z[x]];return z.map(p=>k.S[p])});return {...k,id,dose:+dose,pair_orders:orders};
 }
 const k=K0.key('K0',core,t);return {...k,id,kind:'K0',tape:'K0',d:0,guard:true,spare:F.ids(83).find(p=>!k.read.includes(p)),output_class_F:k.regionF.map(p=>k.deck[p])};
}
const idsfile=JSON.parse(fs.readFileSync(path.join(__dirname,'generated/PILOT_IDS.json'))).ids;
for(const cohort of ['661','680']){
 const env=makeEnv(cohort),chosen=new Set([idsfile[cohort][0],idsfile[cohort][1],idsfile[cohort][4],idsfile[cohort][5]]),names=cohort==='661'?'repeat_map_delay_tension_20261030':'repeat_map_repair_frontier_20261030';
 const jobs=JSON.parse(fs.readFileSync('/Users/vycdev/code/NoitaEyePuzzle/results/'+names+'/generated/main/jobs.json')).filter(q=>chosen.has(q.trial)),fd=fs.openSync(OUT+'/'+cohort+'.jsonl','wx');let previous=-1,b,core;
 for(const q of jobs){if(q.trial!==previous){const v={id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:'main'};b=env.edited(v);b.key=env.makeKey({...v,trial:v.key_trial},b.alphabet.length);core=env.Core.key('RA12',b.key,q.trial);previous=q.trial}
  const src=cohort==='680'&&q.source!=='S0'?env.repair(b,q.trial,q.source):b,k=armKey(env,cohort,q.arm||q.id,core,b.key.read.length,q.trial),enc=src.pt.map(pt=>env.M.codec(k,pt));
  const out={...q,control:false,key:k,output_class_F:k.output_class_F,pt:src.pt,S:enc.map(x=>x.out),source_hash:sha(src.pt),key_hash:sha(k),book:src.book,language:q.trial%9<3?'en':'fi',guards:enc.reduce((s,x)=>s+x.guards,0),selected_guards:enc.reduce((s,x)=>s+x.selected_guards,0)};
  fs.writeSync(fd,JSON.stringify(out)+'\n');
 }
 fs.closeSync(fd);console.log(JSON.stringify({cohort,blocks:[...chosen],packets:jobs.length}));
}
