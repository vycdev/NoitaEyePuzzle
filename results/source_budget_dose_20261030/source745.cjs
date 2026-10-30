'use strict';
const fs=require('fs'),crypto=require('crypto'),S=require('./source743.cjs');
const settings=JSON.parse(fs.readFileSync(__dirname+'/SETTINGS.json')).settings,by=Object.fromEntries(settings.map(x=>[x.id,x]));
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(...tags){let n=crypto.createHash('sha256').update(JSON.stringify([745000000,...tags])).digest().readUInt32LE(0);return {below(k){if(k<=0)throw Error('rng size');n|=0;n=n+0x6D2B79F5|0;let t=Math.imul(n^n>>>15,1|n);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*k);}};}
const lex=new Map();function words(book){if(!lex.has(book.book))lex.set(book.book,[...book.text.matchAll(/[^ ]+ */g)].map(m=>({at:m.index,text:m[0]})));return lex.get(book.book);}
function inheritedProvenance(b,book,i,t){
 let a=b.pt[i][t],p=book.alphabet.indexOf(book.text[b.book.start+t])===a?book.book+':'+(b.book.start+t):'independent-substitution:'+i+':'+t;
 for(const e of b.baseline_events||[])if(e.body===i&&e.at<=t&&t<e.at+e.tokens.length)p=book.book+':'+(e.source+t-e.at);
 for(const e of b.edits||[])if(e.members.includes(i)&&e.at<=t&&t<e.at+e.tokens.length)p=book.book+':'+(e.start+t-e.at);
 return p;
}
function recordSeed(trial,b,book){
 const r=S.rng('source','RECORD_SLOTS',trial),ww=words(book);
 const word=()=>{const w=ww[r.below(ww.length)];return [...w.text].map((x,j)=>({a:book.alphabet.indexOf(x),p:book.book+':'+(w.at+j)}));};
 const contiguous=n=>{const w=ww[r.below(ww.length)],at=Math.min(w.at,book.text.length-n);return [...book.text.slice(at,at+n)].map((x,j)=>({a:book.alphabet.indexOf(x),p:book.book+':'+(at+j)}));};
 Array.from({length:64},word);const cards=Array.from({length:4},()=>contiguous(28+r.below(9)));contiguous(29);Array.from({length:8},word);
 let pt=b.pt.map(s=>s.slice()),provenance=pt.map((s,i)=>s.map((x,t)=>'protected:'+i+':'+t));
 for(let i=0;i<9;i++){let z=[];for(let j=0;j<8;j++){for(let k=0;k<1+(i+j)%2;k++)z.push(...word());z.push(...cards[j%3]);}let n=S.L[i]-S.OPEN[i]-1;pt[i].splice(S.OPEN[i]+1,n,...z.slice(0,n).map(x=>x.a));provenance[i].splice(S.OPEN[i]+1,n,...z.slice(0,n).map(x=>x.p));}
 return {pt,provenance};
}
function make(law,trial,b=null){
 b=b||S.base(trial);if(['BASELINE','UNIFORM'].includes(law))return S.make(law,trial,b);
 const a=by[law];if(!a)throw Error('law '+law);const book=S.Books.load()[trial%9],r=rng('source',law,trial),ww=words(book),A=book.alphabet.length;
 function word(){let w=ww[r.below(ww.length)];return [...w.text].map((c,j)=>({a:book.alphabet.indexOf(c),p:book.book+':'+(w.at+j)}));}
 function span(n){let z=[];while(z.length<n)z.push(...word());return z.slice(0,n);}
 let seed=a.shape==='RECORD_RETURN'?recordSeed(trial,b,book):null;
 let v=b.pt.map((s,i)=>s.map((x,t)=>({a:x,p:'protected:'+i+':'+t})));
 for(let i=0;i<9;i++){let tail=seed?seed.pt[i].slice(S.OPEN[i]+1).map((x,j)=>({a:x,p:seed.provenance[i][S.OPEN[i]+1+j]})):span(S.L[i]-S.OPEN[i]-1);v[i].splice(S.OPEN[i]+1,tail.length,...tail);}
 let quotePlans=[];
 if(a.shape==='PAIR_RETURN'){
  for(let round=0;round<2;round++){
   let bodies=[0,1,2,3,4,5,6,7,8];for(let j=8;j>0;j--){let k=r.below(j+1);[bodies[j],bodies[k]]=[bodies[k],bodies[j]];}
   for(let j=0;j<8;j+=2){let pair=bodies.slice(j,j+2),q=span(32),starts=pair.map((i,k)=>S.OPEN[i]+1+round*36+(k?3:0));
    for(let k=0;k<2;k++){let i=pair[k];v[i].splice(starts[k],32,...q.map(z=>({...z})));}quotePlans.push({round,pair,starts,length:32});
   }
  }
 }
 // Global clock mask retains whole inherited16-letter tiles, not independent letters.
 const tiles=Array.from({length:9},()=>r.below(1000000)<Math.round(a.q*1000000));let offered=0,selected=0;
 for(let i=0;i<9;i++)for(let t=S.OPEN[i]+1;t<S.L[i];t++)if(t>S.OPEN[i]+a.h){offered++;if(tiles[Math.floor(t/16)]){selected++;v[i][t]={a:b.pt[i][t],p:inheritedProvenance(b,book,i,t),retained:true};}}
 // Cap whole provenance groups, retaining at most one occurrence per body.
 let groups=new Map();for(let i=0;i<9;i++)for(let t=S.OPEN[i]+1;t<S.L[i];t++){let p=v[i][t].p;if(!groups.has(p))groups.set(p,[]);groups.get(p).push([i,t]);}
 let bodyOrder=[0,1,2,3,4,5,6,7,8];for(let j=8;j>0;j--){let k=r.below(j+1);[bodyOrder[j],bodyOrder[k]]=[bodyOrder[k],bodyOrder[j]];}
 let budget=0,kept=new Set(),replace=[];
 for(let [p,sites] of groups){if(sites.length<2){kept.add(p);continue;}sites.sort((x,y)=>bodyOrder.indexOf(x[0])-bodyOrder.indexOf(y[0])||x[1]-y[1]);let chosen=[],seen=new Set();for(let x of sites)if(!seen.has(x[0])&&chosen.length<a.degree){chosen.push(x);seen.add(x[0]);}
  if(chosen.length<2||budget+chosen.length>a.budget)chosen=[];else budget+=chosen.length;
  const ks=new Set(chosen.map(x=>x.join(':')));for(let x of sites)if(!ks.has(x.join(':')))replace.push(x);if(chosen.length)kept.add(p);
 }
 // Fresh private public tokens have unique declared book coordinates, also distinct from retained groups.
 let privatePool=[];for(let [i,t] of replace){let z;do{if(!privatePool.length)privatePool=word();z=privatePool.shift();}while(kept.has(z.p));kept.add(z.p);v[i][t]=z;}
 let pt=v.map(s=>s.map(x=>x.a)),out={pt,provenance:v.map(s=>s.map(x=>x.p)),A,law,trial,book:b.book,attempts:1,baseline_attempts:b.structural_attempts||1,plan:{dials:a,tiles,bodyOrder,quotePlans,offered,selected_before_caps:selected,retained_sites:v.flatMap((s,i)=>s.flatMap((z,t)=>z.retained?[[i,t]]:[])),nominal_retention:a.q,repeated_positions:budget,scope:'post-protected declared donor coordinates; protected sites exempt'},source_hash:sha(pt),alphabet:book.alphabet};S.audit(out,b);audit(out,b);return out;
}
function audit(s,b){S.audit(s,b);if(s.law==='BASELINE'||s.law==='UNIFORM')return true;let m=new Map();for(let i=0;i<9;i++)for(let t=S.OPEN[i]+1;t<S.L[i];t++){const p=s.provenance[i][t];if(!m.has(p))m.set(p,[]);m.get(p).push([i,t,s.pt[i][t]]);}let repeated=0;for(let vs of m.values()){if(vs.some(x=>x[2]!==vs[0][2]))throw Error('donor inconsistent');if(vs.length>1){repeated+=vs.length;if(new Set(vs.map(x=>x[0])).size!==vs.length||vs.length>by[s.law].degree)throw Error('degree');}}if(repeated>s.plan.dials.budget||repeated!==s.plan.repeated_positions)throw Error('budget');return true;}
module.exports={...S,make,audit,rng,settings,inheritedProvenance,recordSeed};
if(require.main===module){const [src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');S.TC.codec=()=>{throw Error('cipher forbidden during source audit');};for(let q of jobs){let b=S.base(q.trial);for(let law of ['BASELINE',...settings.map(x=>x.id)]){let s=make(law,q.trial,b);fs.writeSync(fd,JSON.stringify({...s,curves:S.curves(s.pt),equality_graph_hash:sha(S.canonical(s.pt))})+'\n');}}fs.closeSync(fd);}
