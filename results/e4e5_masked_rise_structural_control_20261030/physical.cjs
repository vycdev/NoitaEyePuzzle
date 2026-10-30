'use strict';
const fs=require('fs'),path=require('path');
const root=path.resolve('results/k0_nat_all_books_transfer_completed_20261030/generated/factory');
const dir=root+'/results/k0_source_s2_matched_ladder_20261030';
const TC=require(dir+'/tc109.cjs'), E=require(dir+'/encoders.cjs'), BASE=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs'), D=require(root+'/scripts/marathon8b_detector_20261029.cjs');
function independent(key,pt){let d=key.deck.slice(),last=-1,out=[];for(const a of pt){let v=d[key.read[a]],site=key.read.find(p=>d[p]===last);if(site!==undefined&&site===key.read[a])v=d[d.findIndex((_,i)=>!key.read.includes(i))];if(v===last)throw Error('double');out.push(v);last=v;d=key.actions[a].map(p=>d[p]);}return out;}
function masks(S){let m=S.map(()=>new Set()); for(const h of D.detect(S).canonical){for(let i=h.start;i<h.end;i++)m[h.i].add(i);for(let i=h.other_start;i<h.other_end;i++)m[h.j].add(i)} return m.map(s=>[...s].sort((a,b)=>a-b));}
const jobs=JSON.parse(fs.readFileSync(process.argv[2])); const out=fs.openSync(process.argv[3],'wx');
for(const q of jobs){let k16=TC.makeKey({m:16,level:3,trial:q.seed,c:.015673386},q.alphabet),key=E.key('K0',BASE.key('RA12',k16,q.seed),q.seed), arms={};
 for(const [name,pt] of Object.entries(q.arms)){let S=pt.map(p=>E.codec(key,p).out);if(!pt.every((p,i)=>JSON.stringify(E.codec(key,S[i],true).out)===JSON.stringify(p) && JSON.stringify(independent(key,p))===JSON.stringify(S[i])))throw Error('physical replay');arms[name]={pt,S,endpoint:masks(S)};}
 fs.writeSync(out,JSON.stringify({seed:q.seed,language:q.language,book:q.book,starts:q.starts,arms})+'\n');}
fs.closeSync(out);
