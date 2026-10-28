// Independent finite detector audit; artificial symbols only, no Eye access.
'use strict';
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const D=require('./isomorph_selection_matched_20261028.cjs');
let seed=202610281823;const below=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n);};
function canonical(a){const m=new Map();return a.map(v=>{if(!m.has(v))m.set(v,m.size);return m.get(v);}).join(',');}
function key(h){return [h.i,h.j,h.start,h.end,h.other_start,h.other_end,h.offset,h.length,h.strength].join(':');}
function brute(S){
 const cuts=S.map((s,i)=>{let n=0;for(let j=0;j<i;j++){let t=0;while(t<Math.min(s.length,S[j].length)&&s[t]===S[j][t])t++;n=Math.max(n,t);}return n;});
 const hits=[];
 for(let i=0;i<S.length;i++)for(let j=0;j<S.length;j++)if(i!==j){let x=S[i],y=S[j];
  for(let a=cuts[i];a<x.length;a++)for(let b=cuts[j];b<y.length;b++){
   if(Math.min(x.length-a,y.length-b)<24)continue;
   let n=0;
   while(a+n<x.length&&b+n<y.length&&canonical(x.slice(a,a+n+1))===canonical(y.slice(b,b+n+1)))n++;
   if(n<24)continue;
   if(a>cuts[i]&&b>cuts[j]&&canonical(x.slice(a-1,a+n))===canonical(y.slice(b-1,b+n)))continue;
   let xx=x.slice(a,a+n),yy=y.slice(b,b+n),strength=n-new Set(xx).size,ident=xx.filter((v,k)=>v===yy[k]).length;
   if(strength>=3&&4*ident<=n)hits.push({i,j,start:a,end:a+n,other_start:b,other_end:b+n,offset:b-a,length:n,strength});
  }
 }return hits.map(key).sort();
}
let cases=0,planted=0,renamings=0,inverse=0;
for(let t=0;t<128;t++){
 const alphabet=8+below(76),S=Array.from({length:2+below(2)},()=>Array.from({length:26+below(23)},()=>below(alphabet)));
 if(t>=96){let span=Array.from({length:34},(_,i)=>i<27?i:i-27),perm=Array.from({length:83},(_,i)=>(i+31)%83);S[0]=[82,...span,82];S[1]=[0,...span.map(v=>perm[v]),0];planted++;}
 let out=D.detect(S),actual=out.hits.map(key).sort();assert.deepEqual(actual,brute(S));cases++;
 let P=Array.from({length:83},(_,i)=>(i*37+19)%83),renamed=D.detect(S.map(s=>s.map(v=>P[v])));assert.deepEqual(renamed.hits.map(key).sort(),actual);renamings++;
 for(let h of out.hits){assert(out.hits.some(q=>q.i===h.j&&q.j===h.i&&q.start===h.other_start&&q.other_start===h.start&&q.length===h.length));inverse++;}
}
const result={utc:new Date().toISOString(),status:'PASS',random_or_planted_packets:cases,explicit_relabeled_passages:planted,independent_oracle:'Brute-force all pair starts; canonical first-occurrence equality patterns; full left/right maximality; no sliding maps reused.',paired_brute_matches:cases,label_renaming_packets:renamings,inverse_passage_checks:inverse,scope:'Artificial symbol controls only. This audits detection correctness, not 36-case law power, control discrimination, null false-positive rates, or corpus availability. No Eye input read.'};
fs.writeFileSync(path.join(D.OUT,'DETECTOR_CONTROLS.json'),JSON.stringify(result,null,2)+'\n',{flag:'wx'});console.log(JSON.stringify(result));
