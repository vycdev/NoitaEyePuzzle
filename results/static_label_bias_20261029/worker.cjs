'use strict';
// Step105. Causal supplied-key synthetic hybrids; no Eye access.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),MAIN='/Users/vycdev/code/NoitaEyePuzzle',reads=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){let s=path.resolve(p);if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||/EYE_REPEAT_MAP|EYE_INPUT|\/eye_packets\.jsonl|\/MAPS\.json/.test(s))throw Error('forbidden '+s);reads.add(s);}return original.call(this,p,...args);};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),F=require(ROOT+'/scripts/family_discrimination_20261027.cjs'),C=require(ROOT+'/scripts/card_redteam_20261029.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs'),B=require(MAIN+'/scripts/b_decomposition_20261029.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rand(...tags){return R.A.rng(crypto.createHash('sha256').update(JSON.stringify([105000000,...tags])).digest().readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function makeKey(m,A,trial){
 const k=K.makeKey(m,A,trial),r=R.A.rng(202610290543+400000000+trial*109),base=F.key('cycle83_swap1_100',A,r,{alphabet:'x'.repeat(A)}),pairs=[];
 for(let a=0;a<A;a++){
  let T,ps;do{T=ids(83);ps=[];for(let j=0;j<m;j++){let x=r.below(83),y=r.below(82);if(y>=x)y++;ps.push([x,y]);[T[x],T[y]]=[T[y],T[x]];}}while(base.read.some(p=>base.S[T[p]]===base.read[a]));
  R.eq(T.map(p=>base.S[p]),k.actions[a]);pairs.push(ps);
 }
 return {...k,pairs,favorites:shuffle(ids(83),rand('favorites',trial)).slice(0,41),trial,m};
}
function guard(deck,read,last){if(last<0)return 0;const p=deck.indexOf(last);if(!read.includes(p))return 0;let j=0;while(read.includes(j))j++;[deck[p],deck[j]]=[deck[j],deck[p]];return 1;}
function codec(k,input,hybrid,strength,decode=false){
 let deck=k.deck.slice(),last=-1,phase=1,guards=0,anchors=0,changed=0;const fav=new Set(k.favorites),read=k.read,Rset=new Set(read),out=[];
 for(let t=0;t<input.length;t++){
  guards+=guard(deck,read,last);const bank=read.map(p=>deck[p]),a=decode?bank.indexOf(input[t]):input[t];R.assert(a>=0&&a<read.length,'decode');const c=bank[a];out.push(decode?a:c);
  const r=rand('transition',k.trial,phase,t),before=deck;
  if(hybrid==='Hb'&&strength>0){
   deck=k.S.map(p=>before[p]);
   for(const [x,baseY] of k.pairs[a]){
    const raw=baseY-(baseY>x?1:0),u=(raw+(r.below(1000000000)+.5)/1000000000)/82,ys=ids(83).filter(y=>y!==x);
    const weights=ys.map(y=>Math.exp(strength*((Rset.has(x)?1:0)-(Rset.has(y)?1:0))*((fav.has(deck[y])?1:0)-(fav.has(deck[x])?1:0))));
    let v=u*weights.reduce((s,x)=>s+x,0),y=ys.at(-1);for(let j=0;j<ys.length;j++){v-=weights[j];if(v<=0){y=ys[j];break;}}
    changed+=y!==baseY;[deck[x],deck[y]]=[deck[y],deck[x]];
   }
  }else deck=k.actions[a].map(p=>before[p]);
  if(hybrid==='Ha'&&strength>0){
   // Select departing favourites against the unmodified proposal, then pin all
   // selected old read sites. Distinct destinations keep earlier pins intact.
   const selected=read.filter(p=>fav.has(before[p])&&!Rset.has(deck.indexOf(before[p]))&&(r.below(1000000000)+.5)/1000000000<strength);
   for(const p of selected){const q=deck.indexOf(before[p]);[deck[p],deck[q]]=[deck[q],deck[p]];anchors++;}
  }
  phase=(Math.imul(phase,1664525)+a+1013904223)>>>0;last=c;
 }
 return {out,guards,anchors,changed};
}
function packet(q){
 const p=Q.source(q.trial,'A'),k=makeKey(q.m,p.alphabet.length,q.trial),S=[],trace=[];
 for(const input of p.pt){const z=codec(k,input,q.hybrid,q.strength);R.eq(codec(k,z.out,q.hybrid,q.strength,true).out,input);S.push(z.out);trace.push({guards:z.guards,anchors:z.anchors,changed:z.changed});}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(v=>R.lcp(s,v))),R.PREFIX);R.assert(S.flat().every(x=>Number.isInteger(x)&&x>=0&&x<83),'labels');R.assert(S.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'double');
 if(q.strength===0){for(let i=0;i<9;i++){R.eq(S[i],C.deckCodec(k,p.pt[i]));for(const h of ['Ha','Hb'])R.eq(codec(k,p.pt[i],h,0).out,S[i]);}}
 return {...q,S,pt:p.pt,key:k,values:{...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},key_hash:sha(k),source_hash:sha(p.pt),book:p.book,language:q.trial%9<3?'en':'fi',roundtrip_characters:1027,doubles:0,H:q.detect?D.detect(S).canonical:[],trace};
}
function main(){const [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');for(let i=0;i<jobs.length;i++){R.assert(Date.now()/1000<+deadline,'deadline');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');if((i+1)%32===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');}fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...reads].sort()},null,2)+'\n');}
module.exports={makeKey,codec,packet};if(require.main===module)main();
