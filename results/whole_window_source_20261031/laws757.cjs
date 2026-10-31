'use strict';
const fs=require('fs'),{S,D,O,sha,rng,literal}=require('./source757.cjs');
const settings=JSON.parse(fs.readFileSync(__dirname+'/SETTINGS.json')).settings;
const TREE=[[0,1,2],[3,4,5,6,7,8],[4,6,7,8],[6,7,8]],cache=new Map();
function words(book){if(!cache.has(book.book))cache.set(book.book,[...book.text.matchAll(/[^ ]+ */g)].map(m=>({at:m.index,text:m[0]})));return cache.get(book.book);}
function shuffled(a,r){a=a.slice();for(let j=a.length-1;j>0;j--){let k=r.below(j+1);[a[j],a[k]]=[a[k],a[j]];}return a;}
function make(law,trial,b=null){
 b=b||S.base(trial);if(['BASELINE','UNIFORM','RECORD_SLOTS'].includes(law))return S.make(law,trial,b);
 let dial=settings.find(x=>x.id===law);if(!dial)throw Error('unknown law');let book=S.Books.load()[trial%9],r=rng('source',law,trial),ww=words(book),A=book.alphabet.length;
 function contig(n,used){for(let tries=0;tries<20000;tries++){let w=ww[r.below(ww.length)],at=Math.min(w.at,book.text.length-n),z=[...book.text.slice(at,at+n)].map((c,j)=>({a:book.alphabet.indexOf(c),p:book.book+':'+(at+j)}));if(!z.some(x=>used.has(x.p))){for(let x of z)used.add(x.p);return z;}}throw Error('public donor exhaustion');}
 let rejected=0;
 for(let attempt=1;attempt<=20000;attempt++){
  let busy=S.L.map((n,i)=>Array.from({length:n},(_,t)=>t<=S.OPEN[i])),plans=[],used=new Set(),ok=true,shifts=0;
  function can(members,starts,n){return members.every((i,k)=>starts[k]>S.OPEN[i]&&starts[k]+n<=S.L[i]&&!busy[i].slice(starts[k],starts[k]+n).some(Boolean));}
  function reserve(kind,members,starts,n,meta={}){for(let k=0;k<members.length;k++)busy[members[k]].fill(true,starts[k],starts[k]+n);plans.push({kind,members,starts,length:n,...meta});}
  // Quotation reservation precedes private fill and all same-clock return windows.
  for(let j=0;j<dial.S;j++){
   let c=dial.copies[j],members;
   if(dial.shape==='SEGMENT_RECENSION'){let groups=TREE.filter(g=>g.length>=c),g=groups[r.below(groups.length)];members=shuffled(g,r).slice(0,c).sort((a,b)=>a-b);}
   else members=shuffled([0,1,2,3,4,5,6,7,8],r).slice(0,c).sort((a,b)=>a-b);
   let placed=false;
   for(let tr=0;tr<128;tr++){
    let starts;
    if(dial.shape==='SEGMENT_RECENSION'){
     let lo=Math.max(...members.map(i=>S.OPEN[i]+33)),hi=Math.min(...members.map(i=>S.L[i]-dial.L));if(hi<lo)break;
     let anchor=lo+r.below(hi-lo+1),offsets=members.map(()=>r.below(7)-3);
     // Rare single-letter boundary shifts move the entire next unbroken window.
     if(j&&r.below(8)===0){offsets[offsets.length-1]++;shifts++;}starts=offsets.map(d=>anchor+d);
    }else starts=members.map(i=>S.OPEN[i]+33+r.below(S.L[i]-S.OPEN[i]-dial.L-32));
    if(starts.every((t,k)=>t>=S.OPEN[members[k]]+33)&&can(members,starts,dial.L)){reserve('quotation',members,starts,dial.L,{segment:j});placed=true;break;}
   }
   if(!placed){ok=false;break;}
  }
  if(!ok){rejected++;continue;}
  let target=dial.B0/2,tiles=[],dp=[new Set([0])];
  for(let t=2;t<=56;t+=2){
   let candidates=[];for(let mask=1;mask<512;mask++){let members=[];for(let i=0;i<9;i++)if(mask>>i&1)members.push(i);let c=members.length;if(![2,3,4,6].includes(c)||!TREE.some(g=>members.every(i=>g.includes(i))))continue;
    if(!members.every(i=>t>=S.OPEN[i]+dial.h+1)||!can(members,members.map(()=>t),2))continue;
    let legal=true;for(let i of members)for(let j of members)if(i<j){let f=Math.max(...TREE.filter(g=>g.includes(i)&&g.includes(j)).map(g=>g.length===3?(g[0]===0?24:20):g.length===4?9:5));if(t+1>f+32)legal=false;}if(legal)candidates.push({mask,members,cost:c*(c-1)/2});
   }
   let options=new Map(),counts=new Map();function part(mask,cost,groups){if(mask===511){let n=(counts.get(cost)||0)+1;counts.set(cost,n);if(r.below(n)===0)options.set(cost,groups);return;}let first=0;while(mask>>first&1)first++;part(mask|1<<first,cost,groups);for(let q of candidates)if((q.mask>>first&1)&&!(q.mask&mask))part(mask|q.mask,cost+q.cost,groups.concat([q.members]));}part(0,0,[]);
   tiles.push({t,options});let next=new Set();for(let old of dp[dp.length-1])for(let cost of options.keys())if(old+cost<=target)next.add(old+cost);dp.push(next);
  }
  if(!dp[dp.length-1].has(target)){rejected++;continue;}let ties=0,remaining=target;
  for(let j=tiles.length-1;j>=0;j--){let tile=tiles[j],choices=[...tile.options.keys()].filter(c=>dp[j].has(remaining-c)),cost=choices[r.below(choices.length)];for(let members of tile.options.get(cost))reserve('same_clock',members,members.map(()=>tile.t),2);ties+=2*cost;remaining-=cost;}
  // All inherited post-fork TB3 sites are replaced. The original inherited repeat budget is
  // measured separately and the retained inherited contribution is exactly zero by provenance.
  let v=b.pt.map((s,i)=>s.map((a,t)=>({a,p:'protected:'+i+':'+t})));let filler=[];
  for(let i=0;i<9;i++)for(let t=S.OPEN[i]+1;t<S.L[i];t++)if(!busy[i][t]){
   if(!filler.length){let w=ww[r.below(ww.length)];filler=[...w.text].map((c,j)=>({a:book.alphabet.indexOf(c),p:book.book+':'+(w.at+j)})).filter(x=>!used.has(x.p));}
   if(!filler.length){t--;continue;}let z=filler.shift();if(used.has(z.p)){t--;continue;}used.add(z.p);v[i][t]=z;
  }
  for(let q of plans){let tokens=contig(q.length,used);q.tokens=tokens.map(z=>z.a);q.provenance=tokens.map(z=>z.p);for(let k=0;k<q.members.length;k++)for(let z=0;z<q.length;z++)v[q.members[k]][q.starts[k]+z]={...tokens[z]};}
  let pt=v.map(s=>s.map(z=>z.a)),out={pt,provenance:v.map(s=>s.map(z=>z.p)),A,law,trial,book:b.book,alphabet:book.alphabet,attempts:attempt,baseline_attempts:b.structural_attempts||1,source_hash:sha(pt),plan:{dials:dial,windows:plans,tie_pair_sites:ties,retained_inherited_postfork_coordinates:0,shifts,internal_repeats:0}};
  require('./generated/pinned745/source743.cjs').audit(out,b);check(out);return out;
 }
 return {status:'ILLEGAL_SOURCE',law,trial,attempts:20000,rejected};
}
function check(s){for(let q of s.plan.windows)for(let k=0;k<q.members.length;k++){let i=q.members[k],at=q.starts[k];if(JSON.stringify(s.pt[i].slice(at,at+q.length))!==JSON.stringify(q.tokens))throw Error('final whole window cut');if(JSON.stringify(s.provenance[i].slice(at,at+q.length))!==JSON.stringify(q.provenance))throw Error('final provenance cut');}return true;}
module.exports={make,check,settings};
if(require.main===module){const [src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');for(let q of jobs){let b=S.base(q.trial);for(let law of q.laws){let s=make(law,q.trial,b);fs.writeSync(fd,JSON.stringify(s.status?s:{...s,plaintext_H:literal(s.pt),curves:S.curves(s.pt)})+'\n');}}fs.closeSync(fd);}
