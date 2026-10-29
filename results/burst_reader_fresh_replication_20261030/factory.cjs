'use strict';
// One serial synthetic worker. Published reader/guard engine is imported unchanged.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),vm=require('vm');
const OUT=__dirname,ROOT=path.resolve(OUT,'../..'),GEN=path.join(OUT,'generated');
const ids=n=>Array.from({length:n},(_,i)=>i),eq=(a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error('mismatch');};
const sha=x=>crypto.createHash('sha256').update(typeof x==='string'?x:JSON.stringify(x)).digest('hex');
const allowed=[
 'results/lf_family_joint_card_20261029/encoders.cjs',
 'results/marathon18_late_resync_20261029/encoders.cjs',
 'results/sparse_delay_chart_20261029/encoders.cjs',
 'results/marathon18_late_resync_20261029/tc109.cjs',
 'scripts/mixing_dial_flatness_20261029.cjs','scripts/family_discrimination_20261027.cjs',
 'results/near_class_replication_20261025/generated/sources/pg1400.txt',
 'results/near_class_replication_20261025/generated/sources/pg11940.txt'];
const seen=new Set(),original=fs.readFileSync,aset=new Set(allowed.map(p=>path.join(ROOT,p)));
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!s.startsWith(OUT+path.sep)&&!aset.has(s))throw Error('UNDECLARED '+s);seen.add(s);}return original.call(this,p,...args);};
const E=require('../lf_family_joint_card_20261029/encoders.cjs');
function rng(seed){let x=seed>>>0;return {below(n){x=(x+0x6d2b79f5)>>>0;let z=x;z=Math.imul(z^(z>>>15),z|1);z^=z+Math.imul(z^(z>>>7),z|61);return Math.floor(((z^(z>>>14))>>>0)/4294967296*n);}};}
function tagged(...tags){return rng(crypto.createHash('sha256').update(JSON.stringify(tags)).digest().readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
const R={ids,shuffle,sample:(a,n,r)=>shuffle(a,r).slice(0,n),eq,assert:(x,m)=>{if(!x)throw Error(m);},A:{rng}};
function extract(file,start,end){const t=fs.readFileSync(path.join(ROOT,file),'utf8');return t.slice(t.indexOf(start),t.indexOf(end,t.indexOf(start)));}
// Execute the published TC109 function, with its only consumed base field read.
// The base read is the first shuffle in the published cyclebase/mixing factory.
const tcfn=extract('results/marathon18_late_resync_20261029/tc109.cjs','function makeKey(','\nfunction codec(');
const tcRand=(...tags)=>tagged(109000000,...tags);
const fastK={makeKey:(m,A,trial)=>({read:shuffle(ids(83),rng(202610290543+400000000+trial*109)).slice(0,A)})};
function factory(K){const ctx={R,K,ids,rand:tcRand,shuffle};vm.createContext(ctx);vm.runInContext(tcfn+'\nthis.makeKey=makeKey;',ctx);return ctx.makeKey;}
const baseKey=factory(fastK);
function fullFactory(){
 const c1={R,...R};vm.createContext(c1);vm.runInContext(extract('scripts/family_discrimination_20261027.cjs','function cyclebase(','\nfunction encode(')+'\nthis.F={key};',c1);
 const c2={R,F:c1.F};vm.createContext(c2);vm.runInContext(extract('scripts/mixing_dial_flatness_20261029.cjs','function makeKey(','\nfunction repeatMask(')+'\nthis.K={makeKey};',c2);return factory(c2.K);
}
const books=[{language:'en',book:1400,path:allowed[6],alphabet:'ABCDEFGHIJKLMNOPQRSTUVWXYZ '},{language:'fi',book:11940,path:allowed[7],alphabet:'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '}].map(b=>{
 const raw=fs.readFileSync(path.join(ROOT,b.path)),hash=sha(raw.toString('utf8'));
 let text=raw.toString('utf8'),a=text.search(/\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n/i);if(a>=0)text=text.slice(a+text.slice(a).indexOf('\n')+1);a=text.search(/\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG/i);if(a>=0)text=text.slice(0,a);
 text=text.toUpperCase().replace(b.language==='en'?/[^A-Z]+/g:/[^A-ZÄÖÅ]+/g,' ').trim();return {...b,text,bytes:raw.length,sha256:crypto.createHash('sha256').update(raw).digest('hex')};
});

module.exports={E,ids,eq,sha,rng,tagged,shuffle,books,baseKey,fullFactory,seen,original};
