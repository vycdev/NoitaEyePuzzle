'use strict';
const fs=require('fs'),path=require('path');
const root=path.resolve('results/lf4_opening_masked_rise_20261030/generated/factory');
const TC=require(root+'/results/k0_source_s2_matched_ladder_20261030/tc109.cjs');
const BASE=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs');
const E=require('./lf_encoders.cjs'), D=require(root+'/scripts/marathon8b_detector_20261029.cjs');
// Maintain card->site, independently scatter each card through the inverse action.
function physical(k,pt){const n=k.deck.length,A=k.read.length,loc=Array(n);k.deck.forEach((card,site)=>loc[card]=site);let h=[],last=-1,out=[];
 for(const a of pt){let g=h.reduce((x,y)=>x+y,0),index=k.id==='K0'?a:((g-a)%A+A)%A,site=k.read[index];let card=loc.indexOf(site),spare=Array.from({length:n},(_,i)=>i).find(i=>!k.read.includes(i));if(card===last)card=loc.indexOf(spare);out.push(card);let inv=Array(n);k.actions[a].forEach((old,nu)=>inv[old]=nu);for(let c=0;c<n;c++)loc[c]=inv[loc[c]];last=card;if(k.H)h=h.concat(a).slice(-k.H);}
 return out;}
function masks(S){let m=S.map(()=>new Set());for(const h of D.detect(S).canonical){for(let i=h.start;i<h.end;i++)m[h.i].add(i);for(let i=h.other_start;i<h.other_end;i++)m[h.j].add(i);}return m.map(s=>[...s].sort((a,b)=>a-b));}
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');
for(const q of jobs){const base=TC.makeKey({m:16,level:3,trial:q.seed,c:.015673386},q.alphabet),core=BASE.key('RA12',base,q.seed),carriers={};
 for(const family of ['K0','TC6']){const key=E.key(family,core,q.seed);for(const [arm,pt] of Object.entries(q.arms)){let S=pt.map(p=>E.codec(key,p).out);for(let i=0;i<9;i++){for(const length of [0,1,2,8]){const prefix=pt[i].slice(0,length),enc=E.codec(key,prefix).out;if(JSON.stringify(enc)!==JSON.stringify(physical(key,prefix))||JSON.stringify(E.codec(key,enc,true).out)!==JSON.stringify(prefix))throw Error('finite path mismatch');}if(JSON.stringify(S[i])!==JSON.stringify(physical(key,pt[i]))||JSON.stringify(E.codec(key,S[i],true).out)!==JSON.stringify(pt[i]))throw Error('physical mismatch');}carriers[family+'_'+arm]={pt,S,endpoint:masks(S)};}}
 fs.writeSync(fd,JSON.stringify({seed:q.seed,book:q.book,language:q.language,starts:q.starts,carriers})+'\n');}fs.closeSync(fd);
