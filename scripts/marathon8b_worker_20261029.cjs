'use strict';
const fs=require('fs'),crypto=require('crypto');
const W=require('./marathon8b_sampler_20261029.cjs'),K=require('./marathon8b_deckkeys_20261029.cjs'),D=require('./marathon8b_detector_20261029.cjs'),E=require('./marathon8b_encoders_20261029.cjs'),C=require('./marathon8b_context_20261029.cjs');
const R=require('./related_text_models_20261025.cjs'),B=require('./repetition_structure_20261029.cjs'),P=require('./fingerprint_catalogue_20261029.cjs');
const OPEN=[24,24,24,5,9,5,20,20,20],sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function source(trial,law='default'){
 const p=W.totalEye(trial,.6);if(law==='default')return p;
 const book=B.load()[trial%9],r=R.A.rng(202610298703+trial*157),pt=p.pt.map(s=>s.slice()),A=p.alphabet.length,events=[];
 const natural=n=>{const at=r.below(book.text.length-n);return Array.from(book.text.slice(at,at+n),x=>book.alphabet.indexOf(x));};
 if(law==='response'){
  const response=natural(30);
  for(let i=0;i<9;i++){
   let at=OPEN[i]+1;while(at<pt[i].length){const n=Math.min(4+r.below(9),pt[i].length-at),verse=natural(n);pt[i].splice(at,n,...verse);at+=n;
    const len=Math.min(30,pt[i].length-at);if(len){pt[i].splice(at,len,...response.slice(0,len));if(len===30)events.push({body:i,at,tokens:response});at+=len;}
   }
  }
 }else if(law==='checksum'){
  for(let i=0;i<9;i++){
   for(let at=OPEN[i]+1;at<pt[i].length;at+=5){const g=Array.from({length:4},()=>r.below(10));g.push(g.reduce((a,b)=>a+b,0)%10);const n=Math.min(5,pt[i].length-at);pt[i].splice(at,n,...g.slice(0,n));}
  }
  // Keep every original frozen motif placement exactly, overwriting group edges.
  for(const e of p.events){pt[e.body].splice(e.at,e.tokens.length,...e.tokens);events.push(e);}
 }else throw Error('source law');
 R.eq(pt.map(s=>s.length),R.LENGTHS);R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 for(let i=0;i<9;i++)R.eq(pt[i].slice(0,OPEN[i]+1),p.pt[i].slice(0,OPEN[i]+1));
 return {...p,pt,events,source_law:law};
}
function contextU1Key(A,trial){return P.makeKey({kind:'U1',param:1,mechanical_index:11},A,trial+8703000);}
function contextU1(k,input,decode=false){
 let prev=-1,word=0,hash=0,history=[],t=0,out=[];
 for(const val of input){const q=history.reduce((s,x)=>s+x,0)%3,chart=k.charts[q],pool=R.ids(83).map(j=>k.labels[chart[(j+t-word)%83]]).filter(x=>x!==prev);
  const a=decode?pool.slice(0,k.A).indexOf(val):val;R.assert(a>=0&&a<k.A,'context member');const y=pool[a];out.push(decode?a:y);prev=y;t++;
  if(a===k.A-1){history.push(hash%3);if(history.length>1)history.shift();hash=0;word++;}else hash=(hash+a+1)%3;
 }return out;
}
function packet(q){
 const p=source(q.trial,q.source),A=p.alphabet.length;let key,codec;
 if(['m8','full'].includes(q.id)){key=K.makeKey(q.id==='m8'?8:'full',A,q.trial);codec=E.deckCodec;}
 else if(q.id==='D_U1'){key=contextU1Key(A,q.trial);codec=contextU1;}
 else if(q.id.startsWith('D_')){const id=q.id.slice(2);key=C.key(id,A,q.trial);codec=C.codec;}
 else{key=E.key(q.id,A,q.trial);codec=E.codec;}
 const S=p.pt.map(s=>codec(key,s));S.forEach((s,i)=>R.eq(codec(key,s,true),p.pt[i]));
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 const H=D.detect(S).canonical;
 return {...q,S,H,key_hash:sha(key),source_sha:sha(p.pt),roundtrip_characters:1027,language:q.trial%9<3?'en':'fi',book:p.book,source_events:p.events.map(e=>({body:e.body,at:e.at,length:e.tokens.length})),key_encoding_bytes:Buffer.byteLength(JSON.stringify(key))};
}
function main(){const [src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');if(i%32===0)process.stderr.write(JSON.stringify({done:i,total:jobs.length})+'\n');}fs.closeSync(fd);
}
module.exports={source,packet,contextU1,contextU1Key};if(require.main===module)main();
