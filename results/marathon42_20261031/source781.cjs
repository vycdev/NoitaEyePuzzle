'use strict';
// Source-only recipes. No target receipt, detector, key, cipher, or fitted value is imported.
const fs=require('fs'),crypto=require('crypto');
const Old=require('../marathon37_20261030/source743.cjs'),Books=Old.Books;
const L=[98,102,117,101,136,123,118,119,113],OPEN=[24,24,24,5,9,5,20,20,20];
const LAWS=['CIRCULATION_URN','FOOTNOTE_MATCHING','EDITORIAL_SYNOPSIS','RECORD_LEMMA_FIELDS','CANON_ELISIONS','CUMULATIVE_STANZA','PROTECTED_QUOTE_REVISIONS','RECIPROCAL_WORD_DEBT','READING_TOUR','TWO_PARENT_COLLATION','SENTENCE_REVISION_BRANCHES','INDEXED_ABSTRACTS'];
function rng(...tag){let s=crypto.createHash('sha256').update(JSON.stringify([781000000,...tag])).digest().readUInt32LE(0);return {below(n){if(n<1)throw Error('empty rng');s=(s+0x6d2b79f5)|0;let t=Math.imul(s^(s>>>15),s|1);t^=t+Math.imul(t^(t>>>7),t|61);return Math.floor(((t^(t>>>14))>>>0)/4294967296*n);}};}
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex'),cache=new Map();
function lex(book){if(cache.has(book.book))return cache.get(book.book);const w=[];for(const m of book.text.matchAll(/[^ ]+ */g))w.push({text:m[0],at:m.index});cache.set(book.book,w);return w;}
function shuffle(v,r){v=v.slice();for(let i=v.length-1;i>0;i--){let j=r.below(i+1);[v[i],v[j]]=[v[j],v[i]];}return v;}
function bad24(pt){let bad=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){let f=0;while(f<Math.min(L[i],L[j])&&pt[i][f]===pt[j][f])f++;let n=0;for(let t=f+1;t<Math.min(L[i],L[j]);t++){n=pt[i][t]===pt[j][t]?n+1:0;if(n===24)bad.push([i,j,t-23]);}}return bad;}
function make(law,trial){
 const b=Old.base(trial),book=Books.load()[trial%9],W=lex(book),r=rng('source',law,trial),A=book.alphabet.length;
 if(law==='BASELINE')return {law,trial,pt:b.pt,A,book:book.book,language:trial%9<3?'en':'fi',baseline_attempts:b.structural_attempts||1,plan:[],source_hash:sha(b.pt)};
 const word=()=>W[r.below(W.length)].text;
 function words(n){return Array.from({length:n},word);}
 function passage(n){let at=r.below(W.length-n);return W.slice(at,at+n).map(w=>w.text);}
 const streams=Array.from({length:9},()=>[]),plan=[];
 function add(i,kind,ww,donor=null){let at=streams[i].join('').length;streams[i].push(...ww);plan.push({body:i,kind,donor,start:OPEN[i]+1+at,end:OPEN[i]+1+at+ww.join('').length,text:ww.join('')});}
 const bodies=shuffle(Array.from({length:9},(_,i)=>i),r);
 if(law==='CIRCULATION_URN'){
  // A four-excerpt bulletin. Each excerpt is circulated once to 2..5 distinct readers.
  const lists=Array.from({length:9},()=>[]),donors=Array.from({length:4},()=>passage(6));
  donors.forEach((w,k)=>{for(const i of shuffle(bodies,r).slice(0,2+r.below(4)))lists[i].push(k);});
  for(let i=0;i<9;i++){add(i,'private-introduction',words(1+r.below(3)));for(const k of shuffle(lists[i],r)){add(i,'circulated-excerpt',donors[k],k);add(i,'private-comment',words(1+r.below(3)));}}
 }else if(law==='FOOTNOTE_MATCHING'){
  for(let k=0;k<4;k++){const w=passage(7);for(const i of bodies.slice(2*k,2*k+2)){add(i,'private-reply',words(4));add(i,'one-footnote',w,k);}}
 }else if(law==='EDITORIAL_SYNOPSIS'){
  const master=passage(24),lists=Array.from({length:9},()=>[]);
  for(let k=0;k<4;k++)for(let j=0;j<3;j++)lists[bodies[(3*k+j)%9]].push(k);
  for(let i=0;i<9;i++){add(i,'private-heading',words(1));for(const k of shuffle(lists[i],r)){add(i,'section',master.slice(6*k,6*k+6),k);add(i,'editor-comment',words(2));}}
 }else if(law==='RECORD_LEMMA_FIELDS'){
  const labels=Array.from({length:3},()=>passage(7)),lists=Array.from({length:9},()=>[]);
  labels.forEach((w,k)=>{for(const i of shuffle(bodies,r).slice(0,3+r.below(3)))lists[i].push(k);});
  for(let i=0;i<9;i++)for(const k of lists[i]){add(i,'real-word-field',words(1+r.below(2)));add(i,'unique-form-label',labels[k],k);}
 }else if(law==='CANON_ELISIONS'){
  for(let g=0;g<3;g++){const m=passage(40);for(let v=0;v<3;v++){const i=bodies[3*g+v];add(i,'entry',words(v+1));const w=m.slice(v);for(let j=0;j<w.length;j++)add(i,j%5===4?'voice-elision':'canon-word',j%5===4?words(1):[w[j]],j%5===4?null:`${g}:${j+v}`);}}
 }else if(law==='CUMULATIVE_STANZA'){
  const stanza=Array.from({length:5},()=>passage(6));for(let k=0;k<9;k++){const i=bodies[k];add(i,'private-salutation',words(1+k%3));for(let j=0;j<=Math.floor(k/2);j++){add(i,'cumulative-stanza',stanza[j],j);add(i,'performance-aside',words(1));}}
 }else if(law==='PROTECTED_QUOTE_REVISIONS'){
  for(let g=0;g<3;g++){const m=passage(32);for(let v=0;v<3;v++){const i=bodies[g*3+v];add(i,'private-preface',words(v+1));for(let j=0;j<m.length;){if(j===5||j===17){add(i,'inserted-comment',words(v+1));add(i,'protected-quotation',m.slice(j,j+6),`${g}:${j}`);j+=6;}else {if((j+v)%9!==0)add(i,'revisable-word',[m[j]],`${g}:${j}`);j++;}}}}
 }else if(law==='RECIPROCAL_WORD_DEBT'){
  for(let g=0;g<3;g++){const m=passage(32);for(let v=0;v<3;v++){const i=bodies[g*3+v],insert=word(),len=insert.length;let deletion=m.findIndex((w,j)=>j>=8&&w.length===len);add(i,'private-lead',words(1));for(let j=0;j<m.length;j++){if(j===2+v)add(i,'inserted-word',[insert]);if(j!==deletion)add(i,'common-word',[m[j]],`${g}:${j}`);}}}
 }else if(law==='READING_TOUR'){
  const clauses=Array.from({length:5},()=>passage(6)),used=Array(5).fill(0);
  for(const i of bodies){add(i,'tour-heading',words(1));let k=r.below(5);for(let j=0;j<3;j++,k=(k+1)%5){if(used[k]===5)continue;used[k]++;add(i,'ordered-stop',clauses[k],k);add(i,'reader-response',words(1+r.below(2)));}}
 }else if(law==='TWO_PARENT_COLLATION'){
  const parents=[passage(48),passage(48)];for(let k=0;k<9;k++){const i=bodies[k],p=k%2;add(i,'private-heading',words(1));parents[p].forEach((w,j)=>{if(j%12===11)add(i,'inserted-comparison',words(1));add(i,j%4===3?'variant-word':'parent-word',j%4===3?words(1):[w],j%4===3?null:`${p}:${j}`);});}
 }else if(law==='SENTENCE_REVISION_BRANCHES'){
  // Persistent document tree, whole six-word sentences inserted and deleted.
  const docs=[];for(let k=0;k<9;k++){const m=k?docs[Math.floor((k-1)/2)].map(x=>x.slice()):Array.from({length:5},()=>passage(6));if(k){const p=r.below(m.length);m.splice(p,1);m.splice(r.below(m.length+1),0,passage(6));}docs.push(m);const i=bodies[k];add(i,'private-revision-heading',words(1+k%3));m.forEach((w,j)=>add(i,'revised-sentence',w,sha(w)));}
 }else if(law==='INDEXED_ABSTRACTS'){
  const entries=Array.from({length:9},()=>passage(6)),used=Array(9).fill(0);
  for(const i of bodies){add(i,'private-title',words(1));for(let j=0;j<2;j++){let choices=Array.from({length:9},(_,k)=>k).filter(k=>used[k]<3);const k=choices[r.below(choices.length)];used[k]++;add(i,'abstract-entry',entries[k],k);add(i,'independent-assessment',words(2));}}
 }else throw Error(law);
 const pt=b.pt.map((p,i)=>{let text=streams[i].join('');while(text.length<L[i]-OPEN[i]-1)text+=passage(12).join('');return p.slice(0,OPEN[i]+1).concat(Array.from(text.slice(0,L[i]-OPEN[i]-1),c=>book.alphabet.indexOf(c)));});
 Old.R.eq(pt.map(x=>x.length),L);Old.R.eq(pt.flatMap((p,i)=>pt.slice(i+1).map(q=>Old.R.lcp(p,q))),Old.R.PREFIX);if(pt.some(s=>s.some(a=>a<0||a>=A)))throw Error('alphabet');
 return {law,trial,pt,A,book:book.book,language:trial%9<3?'en':'fi',plan,baseline_attempts:b.structural_attempts||1,source_hash:sha(pt)};
}
module.exports={make,bad24,LAWS,rng,shuffle,L,OPEN,lex};
if(require.main===module){console.log('781_SOURCE_NODE_ENTRY');const hb=()=>fs.writeFileSync(process.env.HEARTBEAT_PATH,String((process.cpuUsage().user+process.cpuUsage().system)/1e6));hb();setInterval(hb,10000).unref();const [input,output]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(input)),fd=fs.openSync(output,'w');for(const j of jobs){let trial=j.trial,drop=[];for(let attempt=0;;attempt++){if(attempt===10000)throw Error('source rejection cap');const s=make(j.law,trial),bad=bad24(s.pt);if(!bad.length){fs.writeSync(fd,JSON.stringify({...s,ordinal:j.ordinal,slot:j.slot,attempts:attempt+1,dropped:drop})+'\n');break;}drop.push({trial,source_hash:s.source_hash,violations:bad});do{trial++;}while((trial%9<3)!==(j.slot===0));}}fs.closeSync(fd);}
