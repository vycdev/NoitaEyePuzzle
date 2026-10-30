'use strict';
// Synthetic public-book sources. The machine is imported unchanged, never fitted.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),Module=require('module');
const P=__dirname,V=P+'/generated/closure/vendor',O=V+'/results/marathon31_delayed_commit_20261030';
const R=require(V+'/scripts/related_text_models_20261025.cjs'),Books=require(V+'/scripts/repetition_structure_20261029.cjs'),TC=require(O+'/tc109.cjs');
// Expose the pinned source-only function without invoking packet(), which encrypts.
const filename=O+'/source.cjs',m=new Module(filename,module);m.filename=filename;m.paths=Module._nodeModulePaths(path.dirname(filename));
m._compile(fs.readFileSync(filename,'utf8')+'\nmodule.exports.sourceOnly=editedSource;\n',filename);
const B=m.exports,OPEN=[24,24,24,5,9,5,20,20,20],L=[98,102,117,101,136,123,118,119,113];
const LAWS=['REVISION_MASTER','CARD_PERMUTE','RECORD_SLOTS','VERSE_RUBATO','GLOSS_INTERLEAVE','RING_CITATION','CHAIN_HANDOFF','RUNIN_REJOIN','CHECKLIST_RATCHET','DIALOGUE_CROSSCUT','MARGINAL_CATCHUP','PALINDROME_QUOTE'];
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(...tags){let s=crypto.createHash('sha256').update(JSON.stringify([743000000,...tags])).digest().readUInt32LE(0);return {below(n){if(n<=0)throw Error('rng size');s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function base(trial){return B.sourceOnly({id:'TB3',trial,source_trial:trial,m:16,level:3,c:.015673386});}
const cache=new Map();
function lexicon(book){if(cache.has(book.book))return cache.get(book.book);let out=[];const re=/[^ ]+ */g;for(const x of book.text.matchAll(re))out.push({at:x.index,text:x[0]});if(!out.length)throw Error('empty corpus');cache.set(book.book,out);return out;}
function tree(S){return S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t)));}
function audit(s,b){R.eq(s.pt.map(x=>x.length),L);R.eq(tree(s.pt),R.PREFIX);for(let i=0;i<9;i++){R.eq(s.pt[i].slice(0,OPEN[i]+1),b.pt[i].slice(0,OPEN[i]+1));if(s.pt[i].some(a=>a<0||a>=s.A))throw Error('alphabet');}return true;}
function make(law,trial,b=null){
 b=b||base(trial);const book=Books.load()[trial%9],words=lexicon(book),r=rng('source',law,trial),A=book.alphabet.length;
 const token=w=>Array.from(w.text,(x,j)=>({a:book.alphabet.indexOf(x),p:book.book+':'+(w.at+j)}));
 const word=()=>token(words[r.below(words.length)]),wordsN=n=>Array.from({length:n},word).flat();
 function span(n){let z=[];while(z.length<n)z.push(...word());return z.slice(0,n);}
 function contiguous(n){const w=words[r.below(words.length)],at=Math.min(w.at,book.text.length-n);return Array.from(book.text.slice(at,at+n),(x,j)=>({a:book.alphabet.indexOf(x),p:book.book+':'+(at+j)}));}
 let pt=b.pt.map(s=>s.slice()),prov=pt.map((s,i)=>s.map((a,t)=>({a,p:'baseline:'+i+':'+t}))),plans=[];
 if(law==='BASELINE')return {...b,A,law,trial,provenance:prov.map(x=>x.map(z=>z.p)),attempts:1,plan:[],source_hash:sha(pt)};
 if(law==='UNIFORM'){
  for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<L[i];t++)prov[i][t]={a:r.below(A),p:'uniform:'+i+':'+t};
 }else{
  const master=Array.from({length:64},word),cards=Array.from({length:4},()=>contiguous(28+r.below(9))),refrain=contiguous(29),quote=Array.from({length:8},word),ring=master.flat();
  for(let i=0;i<9;i++){
   let stream=[],plan={body:i,free:OPEN[i]+1,operations:[]};
   const add=(kind,z,meta={})=>{plan.operations.push({kind,start:stream.length,length:z.length,...meta});stream.push(...z);};
   if(law==='REVISION_MASTER'){
    add('private-lead',wordsN(1+i%3));
    master.forEach((w,j)=>{if((j+i)%7===0){plan.operations.push({kind:'delete-word',word:j});return;}if((j+2*i)%9===0)add('insert-word',word());add('master-word',w,{word:j});});
   }else if(law==='CARD_PERMUTE'){
    let order=[0,1,2,3];for(let j=3;j>0;j--){const k=r.below(j+1);[order[k],order[j]]=[order[j],order[k]];}add('private-lead',word());order.forEach(c=>add('card',cards[c],{card:c}));
   }else if(law==='RECORD_SLOTS'){
    for(let j=0;j<8;j++){add('value-slot',wordsN(1+(i+j)%2));add('form-label',cards[j%3],{card:j%3});}
   }else if(law==='VERSE_RUBATO'){
    for(let j=0;j<6;j++){add('private-line',wordsN(1+(i+j)%3));add('refrain',refrain);}
   }else if(law==='GLOSS_INTERLEAVE'){
    add('private-lead',wordsN(1+i%2));for(let j=0;j<8;j++){add('quotation',cards[j%4],{card:j%4});add('gloss',wordsN(1+(i+j)%3));}
   }else if(law==='RING_CITATION'){
    const at=master.slice(0,(3*i)%32).flat().length;add('circular-citation',ring.slice(at).concat(ring.slice(0,at)),{rotation_word:(3*i)%32});
   }else if(law==='CHAIN_HANDOFF'){
    add('private-lead',wordsN(1+i%3));if(i){const parent=Math.floor((i-1)/2),start=OPEN[parent]+1+r.below(8);add('earlier-body-quotation',prov[parent].slice(start,start+34),{parent,start});}add('private-tail',wordsN(80));
   }else if(law==='RUNIN_REJOIN'){
    add('private-runin',span(31-OPEN[i]-1));add('same-clock-master',ring);
   }else if(law==='CHECKLIST_RATCHET'){
    for(let j=0;j<12;j++){add('value-slot',word());const k=3+(i+j)%5;add('cumulative-rubric',master.slice(0,k).flat(),{words:k});}
   }else if(law==='DIALOGUE_CROSSCUT'){
    const orders=[[0,0,1],[1,0,1],[1,1,0]];for(let j=0;j<8;j++){add('private-response',wordsN(1+i%2));const c=orders[i%3][j%3];add('shared-voice',cards[c],{voice:c});}
   }else if(law==='MARGINAL_CATCHUP'){
    // Each annotation occupies exactly sixteen characters; common text resumes on record boundaries.
    for(let j=0;j<8;j++){add('fixed-width-annotation',span(16));add('common-rubric',cards[j%3],{card:j%3});}
   }else if(law==='PALINDROME_QUOTE'){
    for(let j=0;j<5;j++){add('private-line',wordsN(1+i%3));add('quote-forward',quote.flat());add('private-turn',word());add('quote-word-reverse',quote.slice().reverse().flat());}
   }else throw Error('unknown law '+law);
   const needed=L[i]-OPEN[i]-1;while(stream.length<needed)add('padding-word',word());prov[i].splice(OPEN[i]+1,needed,...stream.slice(0,needed));plans.push(plan);
  }
 }
 pt=prov.map(s=>s.map(z=>z.a));const out={pt,provenance:prov.map(s=>s.map(z=>z.p)),A,law,trial,book:b.book,attempts:1,plan:plans,baseline_hash:sha(b.pt),source_hash:sha(pt),alphabet:book.alphabet};audit(out,b);return out;
}
function canonical(S){const ids=new Map();return S.flat().map(x=>{if(!ids.has(x))ids.set(x,ids.size);return ids.get(x);});}
function curves(S){
 let same=Array(64).fill(0),cross=Array(64).fill(0),opp=Array(64).fill(0),crossOpp=Array(64).fill(0);
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  let d=R.lcp(S[i],S[j]),index=new Map();
  for(let u=d+1;u+8<=S[j].length;u++){const k=S[j].slice(u,u+8).join(',');if(!index.has(k))index.set(k,[]);index.get(k).push(u);}
  for(let g=1;g<=64;g++){let t=d+g;if(t<Math.min(S[i].length,S[j].length)){opp[g-1]++;same[g-1]+=+(S[i][t]===S[j][t]);}if(t+8<=S[i].length){crossOpp[g-1]++;const a=index.get(S[i].slice(t,t+8).join(','))||[];cross[g-1]+=+a.some(u=>u!==t);}}
 }
 const bins=[[0,4],[4,8],[8,16],[16,32],[32,64]],rates=(a,o)=>bins.map(([x,y])=>a.slice(x,y).reduce((a,b)=>a+b,0)/o.slice(x,y).reduce((a,b)=>a+b,0));
 return {same,cross,opp,crossOpp,same_bins:rates(same,opp),cross_bins:rates(cross,crossOpp)};
}
function bits(s){const c=new Map();for(let i=0;i<9;i++)for(let t=OPEN[i]+1;t<L[i];t++){const p=s.provenance[i][t];c.set(p,(c.get(p)||0)+1);}const rank=[...c.values()].reduce((a,n)=>a+Math.max(0,n-1),0);return {rank,conditional_iid_uniform_bits:rank*Math.log2(s.A),meaning:'Equality constraints among repeated public donor coordinates, conditional on revealed source plan, iid uniform alphabet reference only; no Eye/key bits removed'};}
module.exports={make,base,curves,bits,canonical,audit,rng,LAWS,OPEN,L,R,Books,TC};
if(require.main===module){const [src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src));const fd=fs.openSync(dst,'wx');for(const q of jobs){const b=base(q.trial);for(const law of q.laws){const s=make(law,q.trial,b);fs.writeSync(fd,JSON.stringify({...s,curves:curves(s.pt),bits:bits(s),equality_graph_hash:sha(canonical(s.pt))})+'\n');}}fs.closeSync(fd);}
