'use strict';
const fs=require('fs'),crypto=require('crypto'),S=require('./generated/pinned745/source745.cjs');
const O=__dirname+'/generated/pinned745/generated/closure/vendor/results/marathon31_delayed_commit_20261030',D=require(O+'/detector.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(...tags){let n=crypto.createHash('sha256').update(JSON.stringify([757000000,...tags])).digest().readUInt32LE(0);return {below(k){if(k<=0)throw Error('rng');n=n+0x6D2B79F5|0;let t=Math.imul(n^n>>>15,1|n);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*k);}};}
function literal(pt,min=24){let H=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)for(let d=1-pt[i].length;d<pt[j].length;d++){
 let lo=Math.max(S.OPEN[i]+1,S.OPEN[j]+1-d,0,-d),hi=Math.min(pt[i].length,pt[j].length-d),start=lo;
 for(let t=lo;t<=hi;t++)if(t===hi||pt[i][t]!==pt[j][t+d]){if(t-start>=min)H.push({i,j,start,other_start:start+d,length:t-start});start=t+1;}
 }return H;}
function recordPlans(trial,b,book){
 const r=S.rng('source','RECORD_SLOTS',trial),ww=[...book.text.matchAll(/[^ ]+ */g)].map(m=>({at:m.index,text:m[0]}));
 function word(){let w=ww[r.below(ww.length)];return [...w.text].map((x,j)=>({a:book.alphabet.indexOf(x),p:book.book+':'+(w.at+j)}));}
 function contig(n){let w=ww[r.below(ww.length)],at=Math.min(w.at,book.text.length-n);return [...book.text.slice(at,at+n)].map((x,j)=>({a:book.alphabet.indexOf(x),p:book.book+':'+(at+j)}));}
 Array.from({length:64},word);let cards=Array.from({length:4},()=>contig(28+r.below(9)));contig(29);Array.from({length:8},word);let out=[];
 for(let i=0;i<9;i++){let at=S.OPEN[i]+1;for(let j=0;j<8;j++){for(let k=0;k<1+(i+j)%2;k++)at+=word().length;if(at<S.L[i])out.push({members:[i],starts:[at],length:cards[j%3].length,tokens:cards[j%3]});at+=cards[j%3].length;}}
 return out;
}
function fragmentation(src,b){let book=S.Books.load()[src.trial%9],plans=[];
 if(src.law.startsWith('PAIR_RETURN'))plans=src.plan.quotePlans.map(q=>({...q,members:q.pair}));
 else if(src.law.startsWith('RECORD_RETURN'))plans=recordPlans(src.trial,b,book);
 else plans=(b.baseline_events||[]).map(e=>({members:[e.body],starts:[e.at],length:e.tokens.length,raw:e.tokens})).concat((b.edits||[]).map(e=>({members:e.members,starts:e.members.map(()=>e.at),length:e.tokens.length,raw:e.tokens})));
 let counts={whole:0,cut_detectable:0,below_min:0,endpoint_truncated:0,total:0};
 for(let q of plans)for(let k=0;k<q.members.length;k++){
  let i=q.members[k],at=q.starts[k],ok=[];
  for(let z=0;z<q.length;z++){
   if(src.law.startsWith('PAIR_RETURN')){let other=q.members[1-k],u=q.starts[1-k]+z;let p=src.provenance[i][at+z];ok.push(at+z<src.pt[i].length&&p===src.provenance[other][u]&&!(src.plan.retained_sites||[]).some(x=>x[0]===i&&x[1]===at+z));}
   else if(src.law.startsWith('RECORD_RETURN'))ok.push(at+z<src.pt[i].length&&src.provenance[i][at+z]===q.tokens[z].p);
   else ok.push(at+z<src.pt[i].length&&src.pt[i][at+z]===q.raw[z]);
  }
  let best=0,n=0;for(let v of ok){n=v?n+1:0;best=Math.max(best,n);}counts.total++;counts.endpoint_truncated+=at+q.length>S.L[i];counts[ok.every(Boolean)?'whole':best>=24?'cut_detectable':'below_min']++;
 }return counts;
}
module.exports={S,D,O,sha,rng,literal,fragmentation};
if(require.main===module){const [mode,src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');for(let q of jobs){if(mode==='redetect'){fs.writeSync(fd,JSON.stringify({...q,H:D.detect(q.S).H,plaintext_H:literal(q.pt)})+'\n');continue;}let b=S.base(q.trial);for(let law of q.laws){let s=S.make(law,q.trial,b);fs.writeSync(fd,JSON.stringify({...s,plaintext_H:literal(s.pt),fragmentation:fragmentation(s,b),curves:S.curves(s.pt)})+'\n');}}fs.closeSync(fd);}
