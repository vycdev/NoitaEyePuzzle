// Synthetic mechanism generators and the unchanged frozen passage detector.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const R=require('./related_text_models_20261025.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
const E=require('./repeat_map_redteam_synthetic_20261029.cjs');
const B=require('./repetition_structure_20261029.cjs');
const P=require('./fingerprint_catalogue_20261029.cjs');
const F=require('./family_discrimination_20261027.cjs');
const ROOT=path.resolve(__dirname,'..'),OUT=ROOT+'/results/idea_marathon_6_20261029',GEN=OUT+'/generated';
const mod=x=>(x%83+83)%83,compose=(a,b)=>b.map(x=>a[x]),inv=p=>p.map((_,x)=>p.indexOf(x));
function clock(stage){const elapsed=(Date.now()-Date.parse('2026-10-29T04:54:06Z'))/1000;R.assert(elapsed<10800,'hard cap');fs.appendFileSync(OUT+'/CLOCK.jsonl',JSON.stringify({stage,utc:new Date().toISOString(),awake_seconds:elapsed})+'\n');}
function sourceTrials(base){let en=[],fi=[];for(let t=base;en.length<8||fi.length<8;t++){if(t%9<3){if(en.length<8)en.push(t);}else if(fi.length<8)fi.push(t);}return [...en,...fi];}
function randKey(id,A,trial){
 const r=R.A.rng(202610290654+trial*179+Number(id.slice(1))*1000003),labels=R.shuffle(R.ids(83),r);
 // Even readers, so a shift by one always prevents adjacent equal output.
 const read=R.sample(R.ids(41).map(x=>2*x),A,r),weights=R.ids(A).map(()=>1+r.below(82));
 const shifts=R.ids(A).map((_,a)=>{const ok=R.ids(82).map(x=>x+1).filter(w=>read.every(q=>mod(w+q)!==read[a]));return ok[r.below(ok.length)];});
 const charts=R.ids(3).map(()=>R.shuffle(R.ids(83),r));
 const affine=id==='M01'?R.ids(A).map((_,a)=>{let ok=[];for(let u=1;u<83;u++)for(let v=0;v<83;v++)if(read.every(q=>mod(u*q+v)!==read[a]))ok.push([u,v]);return ok[r.below(ok.length)];}):[];
 return {id,A,labels,read,weights,shifts,charts,affine,rseed:trial,edge:R.ids(A).map(()=>R.shuffle(R.ids(83),r))};
}
function codec(k,input,decode=false){
 const id=k.id,A=k.A,read=k.read,lab=k.labels;let hist=[],h=0,m=1,v=0,prev=-1,wordhash=0,era=0,run=0,t=0,word=[],cache=[],d=R.ids(83),out=[];
 const local=(history,a,n)=>{let q=a+1;for(let j=1;j<=n;j++)q=mod(q*7+(history.at(-j)??0)+1);return q;};
 function emit(a){
  const last=hist.at(-1)??0,second=hist.at(-2)??0;let x;
  if(id==='M01')x=mod(m*read[a]+v);
  else if(id==='M02')x=d[read[a]];
  else if(id==='M03')x=d[read[a]];
  else if(id==='M04')x=d[read[a]];
  else if(id==='M05')x=k.charts[era%3][mod(read[a]+h)];
  else if(id==='M06')x=k.charts[era%3][mod(read[a]+h)];
  else if(id==='M07')x=mod(read[a]+h+3*last);
  else if(id==='M08')x=mod(h+k.edge[last][read[a]]);
  else if(id==='M09')x=mod(read[a]+h+last*7+second*11);
  else if(id==='M10')x=mod(read[a]+h+(last===second?17:local(hist,0,2)));
  else if(id==='M11')x=mod(read[a]+h+local(hist,0,4));
  else if(id==='M12')x=mod(read[a]+h+v);
  else if(id==='M13')x=mod(read[a]+h+((era%7)<3?11:0)+((run%11)<5?19:0));
  else if(id==='M14')x=k.charts[era%3][mod(read[a]+h)];
  else if(id==='M15')x=d[read[a]];
  else if(id==='M16')x=k.charts[era%3][mod(read[a]+h)];
  else if(id==='M17')x=d[read[a]];
  else x=mod(read[a]+h+hist.slice(-4).reduce((s,b)=>s+b,0));
  return lab[x];
 }
 for(let val of input){
  let a=val;if(decode){const hits=R.ids(A).filter(a=>emit(a)===val);if(hits.length!==1)return null;a=hits[0];}
  const y=emit(a);out.push(decode?a:y);
  if(id==='M01'){let [u,w]=k.affine[a];v=mod(v+m*w);m=mod(m*u);}
  else if(id==='M02'){let shift=k.shifts[a];d=R.ids(83).map(x=>d[mod(x+shift)]);}
  else if(id==='M03'){const g=R.ids(83).map(x=>mod((x+a+1)**3));d=g.map(x=>d[x]);}
  else if(id==='M04'){
   // One reader-safe fixed permutation per letter: a reversal commutator,
   // repaired by cycling its image until no reader maps to the emitting reader.
   const g=k.actions[a];d=g.map(x=>d[x]);
  }else if(id==='M15'){
   const n=2+((lastCode(hist)+a)%81);d=d.slice(0,n).reverse().concat(d.slice(n));d=d.slice(1).concat(d[0]);
  }else if(id==='M17'){
   const pos=mod((lastCode(hist)*A+a));const q=d.splice(pos,1)[0];d.unshift(q);d=d.slice(1).concat(d[0]);
  }
  if(id==='M12'){h=mod(h+(a+1)*v+1);v=mod(v+a+1);}
  else h=mod(h+k.weights[a]);
  run=a===hist.at(-1)?run+1:0;
  if(id==='M13'){era+=a%3===0;run+=a%5===0;}
  wordhash=mod(wordhash*7+a+1);word.push(a);
  if(a===A-1){
   if(['M05','M14'].includes(id))era=(era+wordhash)%3;
   if(id==='M06'&&(wordhash%5===0))era++;
   if(id==='M16'){const key=word.join(',');let j=cache.indexOf(key);if(j<0){cache.push(key);j=cache.length-1;}era=j%3;if(cache.length>16)cache.shift();}
   wordhash=0;word=[];
  }
  hist.push(a);prev=y;t++;
 }
 return out;
}
function lastCode(h){return h.at(-1)??0;}
function key(id,A,trial){const k=randKey(id,A,trial);
 if(id==='M04'){k.actions=R.ids(A).map((_,a)=>{
  const r=R.A.rng(779+trial*19+a),p=R.shuffle(R.ids(83),r),q=R.ids(83).map(x=>mod(x+2+a));
  let g=compose(compose(p,q),compose(inv(p),inv(q)));
  for(let shift=0;shift<83;shift++){const z=g.map(x=>mod(x+shift));if(k.read.every(b=>z[b]!==k.read[a]))return z;}
  throw Error('no legal commutator shift');
 });}return k;}
function encoder(id,p,trial){
 if(['rotation','cycle3','xgak'].includes(id)){const mi={rotation:0,cycle3:3,xgak:4}[id],k=P.makeKey(B.cells[mi],p.alphabet.length,trial+4100000);return {S:p.pt.map(s=>F.encode(k,s)),roundtrip:p.pt.every(s=>JSON.stringify(F.decode(k,F.encode(k,s)))===JSON.stringify(s)),k};}
 const k=key(id,p.alphabet.length,trial),S=p.pt.map(s=>codec(k,s));
 return {S,roundtrip:p.pt.every((s,i)=>JSON.stringify(codec(k,S[i],true))===JSON.stringify(s)),k};
}
function features(S,H){
 const flat=S.flat(),counts=R.ids(83).map(x=>flat.filter(y=>x===y).length),mean=flat.length/83;
 const offsets=new Map();for(let h of H){const q=h.i+','+h.j;if(!offsets.has(q))offsets.set(q,new Set());offsets.get(q).add(h.offset);}
 let conflicts=0,ownConflicts=0,comm=0,opp=0;
 for(let h of H){const f=new Map(),g=new Map();for(let [x,y]of h.arrows){ownConflicts+=(f.has(x)&&f.get(x)!==y)||(g.has(y)&&g.get(y)!==x);f.set(x,y);g.set(y,x);}}
 for(let i=0;i<H.length;i++)for(let j=i+1;j<H.length;j++){
  const a=H[i],b=H[j],f=new Map(a.arrows),g=new Map(b.arrows);
  if(a.i===b.i&&a.j===b.j&&a.offset===b.offset)for(let[x,y]of f)if(g.has(x))conflicts+=g.get(x)!==y;
  for(let[x,y]of f)if(g.has(x)&&f.has(g.get(x))&&g.has(y)){opp++;comm+=f.get(g.get(x))!==g.get(y);}
 }
 return {doubles:S.reduce((n,s)=>n+s.slice(1).filter((x,t)=>x===s[t]).length,0),flatness:counts.reduce((s,n)=>s+(n-mean)**2/mean,0),passages:H.length,max_offsets:Math.max(0,...[...offsets.values()].map(s=>s.size)),noncommuting:comm,commutator_opportunities:opp,column_conflicts:ownConflicts,position_overlap_breaks:conflicts};
}
function recall(p,H){
 // Full declared repeats, not recovered fringe: a hit must cover at least
 // 24 aligned motif coordinates. Cross copies only: frozen detector has no self scan.
 let total=0,found=0;const events=p.events;
 for(let i=0;i<events.length;i++)for(let j=i+1;j<events.length;j++){
  let a=events[i],b=events[j];if(a.body===b.body)continue;if(a.body>b.body)[a,b]=[b,a];
  const L=Math.min(a.tokens.length,b.tokens.length);if(L<24)continue;total++;
  const d=b.at-a.at;found+=H.some(h=>h.i===a.body&&h.j===b.body&&h.offset===d&&Math.min(h.end,a.at+L)-Math.max(h.start,a.at)>=24);
 }return {found,total,rate:total?found/total:null};
}
function counterInput(S,H){let out=[S.length+' '+H.length,...S.map(s=>s.length+' '+s.join(' '))];for(let h of H)out.push([h.i,h.j,h.start,h.end,h.offset,0,h.arrows.length,...h.arrows.flat()].join(' '));return out.join('\n')+'\n';}
function batch(stage,ids,base){clock(stage+'_before');const trials=sourceTrials(base),f=fs.openSync(GEN+'/'+stage+'_packets.jsonl','wx');let rows=[];
 for(let id of ids){const begin=Date.now();for(let trial of trials){R.assert((Date.now()-begin)/1000<600,'idea cap');const p=E.eyeVariant(trial);R.assert(p.status==='ok','packing');let q=encoder(id,p,trial),H=D.detect(q.S).canonical,v=features(q.S,H),rr=recall(p,H);
  const row={id,trial,language:p.book.language,book:p.book,roundtrip:q.roundtrip,...v,repeat:rr};rows.push(row);fs.writeSync(f,JSON.stringify({id,trial,S:q.S,H,events:p.events,row})+'\n');
 }console.log(JSON.stringify({id,stage,n:16,seconds:(Date.now()-begin)/1000}));}
 fs.closeSync(f);fs.writeFileSync(GEN+'/'+stage+'_rows.json',JSON.stringify(rows)+'\n');clock(stage+'_after');}
module.exports={clock,sourceTrials,key,codec,encoder,features,recall,counterInput};
if(require.main===module){const mode=process.argv[2];if(mode==='pilot')batch(mode,['rotation','cycle3','xgak'],16000000);else if(mode==='mechanisms')batch(mode,R.ids(18).map(i=>'M'+String(i+1).padStart(2,'0')),16100000);}
