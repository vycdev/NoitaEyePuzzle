'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),MAIN='/Users/vycdev/code/NoitaEyePuzzle',reads=new Set(),original=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){let s=path.resolve(p);if(s.includes('/scratch/')||s.endsWith('/data/derived/messages.json')||/EYE_REPEAT_MAP|EYE_INPUT|\/eye_packets\.jsonl|\/MAPS\.json/.test(s))throw Error('forbidden input '+s);reads.add(s);}return original.call(this,p,...args);};
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs'),K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),C=require(ROOT+'/scripts/card_redteam_20261029.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const B=require(MAIN+'/scripts/b_decomposition_20261029.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rand(...tag){let h=crypto.createHash('sha256').update(JSON.stringify([101000000,...tag])).digest();return R.A.rng(h.readUInt32LE(0));}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){let j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function invert(p){let q=[];p.forEach((v,i)=>q[v]=i);return q;}
function key(id,A,trial){
 let sizes=id==='MB'?[4,28]:['SS','PV','WP','OA'].includes(id)?[8,24]:[id==='HF'?20:id==='MP'||id==='TI'?12:16];
 let ks=Object.fromEntries(sizes.map(m=>[m,K.makeKey(m,A,trial)])),base=ks[sizes[0]];
 for(const k of Object.values(ks))for(const f of ['deck','S','read'])R.eq(k[f],base[f]);
 const r=rand('extras',id,trial),extra={schedule:ids(136).map(()=>r.below(1000000)),coin:ids(A).map(()=>r.below(2)),homophone:shuffle(ids(83),r),favorites:shuffle(ids(83),r).slice(0,41),message_decks:ids(9).map(()=>shuffle(ids(83),r)),perturb:ids(9).map(()=>ids(4).map(()=>{let x=r.below(83),y=r.below(82);if(y>=x)y++;return [x,y];}))};
 return {id,A,trial,sizes,ks,...extra};
}
function guard(deck,read,last){if(last<0)return;let p=deck.indexOf(last);if(!read.includes(p))return;let j=0;while(read.includes(j))j++;[deck[p],deck[j]]=[deck[j],deck[p]];}
function restore(deck,target,sites){for(const p of sites){let q=deck.indexOf(target[p]);[deck[p],deck[q]]=[deck[q],deck[p]];}}
function codec(k,input,message,decode=false){
 const id=k.id,base=k.ks[k.sizes[0]],read=base.read,A=k.A;let deck=base.deck.slice(),other=base.deck.slice(),last=-1,prev=0,word=0,regime=0,phase=1;
 const counts=Array(A).fill(0),out=[],fav=new Set(k.favorites);let repairs=0;if(id==='MB')regime=k.schedule[135]<573505.3607123387?1:0;
 for(let t=0;t<input.length;t++){
  if(t===25&&id==='MP')for(const [x,y] of k.perturb[message])[deck[x],deck[y]]=[deck[y],deck[x]];
  if(t===25&&id==='TI')other=k.message_decks[message].slice();
  let which=id==='TI'&&t%2===1?other:deck,bank;
  if(id==='HF'&&t%4===0){
   bank=ids(A).map(a=>{let pool=k.homophone.slice(2*a,2*a+2),j=counts[a]%2;return pool[j]===last?pool[1-j]:pool[j];});
  }else if(id==='UR'){
   const r=rand('urn-bank',k.trial,phase),order=ids(83).map(x=>({x,v:-Math.log((r.below(1000000000)+.5)/1000000000)/Math.exp(fav.has(x)?.22:-.22)}));
   order.sort((a,b)=>a.v-b.v||a.x-b.x);bank=order.filter(z=>z.x!==last).slice(0,A).map(z=>z.x);
  }else {let before=which.slice();guard(which,read,last);repairs+=sha(before)!==sha(which);bank=read.map(p=>which[p]);}
  const a=decode?bank.indexOf(input[t]):input[t];if(a<0||a>=A)throw Error('invalid supplied ciphertext');const c=bank[a];out.push(decode?a:c);
  let m=k.sizes[0];
  if(id==='MB'){if(k.schedule[t]<(regime?106623.65982191532:143376.34017808468))regime=1-regime;m=regime?28:4;}
  if(id==='SS')m=regime?24:8;
  if(id==='PV')m=k.coin[prev]?24:8;
  if(id==='WP')m=word%2?24:8;
  if(id==='OA')m=last>=0&&last%2?24:8;
  if(id!=='UR'){
   let action=k.ks[m].actions[a];if(id==='RC'&&counts[a]%2)action=invert(action);
   const next=action.map(p=>which[p]);if(id==='TI'&&t%2===1)other=next;else deck=next;
   if(id==='PR'&&(t+1)%8===0)restore(deck,base.deck,ids(8));
   if(id==='SR')restore(deck,base.deck,ids(8));
  }
  counts[a]++;word=a===A-1?0:word+1;if(id==='SS'&&a===A-1)regime=1-regime;
  phase=(Math.imul(phase,1664525)+a+1013904223)>>>0;last=c;prev=a;
 }
 return {out,repairs};
}
function packet(q){
 if(['m8','m20','full'].includes(q.id)){
  const z=Q.packet({law:q.id,trial:q.trial,key_trial:q.trial,arm:'A',stage:q.stage});
  return {...q,S:z.S,values:{...z.values,...B.measure(z.S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])},key_hash:z.key_hash,source_hash:z.source_hash,book:z.book,language:z.language,roundtrip_characters:1027,doubles:0,H:D.detect(z.S).canonical};
 }
 const p=Q.source(q.trial,'A'),k=key(q.id,p.alphabet.length,q.trial),S=[],repairs=[];
 for(let i=0;i<9;i++){let z=codec(k,p.pt[i],i);R.eq(codec(k,z.out,i,true).out,p.pt[i]);S.push(z.out);repairs.push(z.repairs);}
 const doubles=S.reduce((n,s)=>n+s.filter((x,t)=>t&&x===s[t-1]).length,0),prefix=S.flatMap((s,i)=>S.slice(i+1).map(v=>R.lcp(s,v)));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.assert(S.flat().every(x=>Number.isInteger(x)&&x>=0&&x<83),'labels');R.eq(prefix,R.PREFIX);R.assert(!doubles,'adjacent doubles');
 const v={...Q.measure(S),...B.measure(S,{open:[24,24,24,5,9,5,20,20,20]},['C6'])};R.eq(v.opportunities32,1152);R.eq(v.drop_opportunities32,1120);
 return {...q,S,pt:p.pt,key:k,values:v,key_hash:sha(k),source_hash:sha(p.pt),book:p.book,language:q.trial%9<3?'en':'fi',roundtrip_characters:1027,doubles,H:q.detect?D.detect(S).canonical:[],repairs};
}
function calibration(spec){
 let result={};for(const m of [4,8,12,16,24,28]){let vals=[];for(const q of spec){let A=q.trial%9<3?27:30,k=K.makeKey(m,A,q.trial);if(q.law==='m'+m)R.eq(sha(k),q.key_hash);let inv=invert(k.S);for(const U of k.actions)vals.push(U.reduce((n,p,i)=>n+(inv[p]!==i),0));}result[m]={n:vals.length,mean:vals.reduce((a,b)=>a+b)/vals.length};}return result;
}
function main(){let [mode,src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src));
 if(mode==='calibration')fs.writeFileSync(dst,JSON.stringify(calibration(jobs),null,2)+'\n',{flag:'wx'});
 else {let fd=fs.openSync(dst,'wx');for(let i=0;i<jobs.length;i++){if(Date.now()/1000>=+deadline)throw Error('deadline');let z;try{z=packet(jobs[i]);}catch(e){if(mode!=='validate')throw e;z={...jobs[i],KILL:e.message};}fs.writeSync(fd,JSON.stringify(z)+'\n');if((i+1)%32===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');}fs.closeSync(fd);}
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({reads:[...reads].sort(),synthetic_only:true},null,2)+'\n',{flag:'wx'});
}
module.exports={key,codec,packet};if(require.main===module)main();
