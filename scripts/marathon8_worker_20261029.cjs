'use strict';
const fs=require('fs'),crypto=require('crypto');
const W=require('./marathon8_sampler_20261029.cjs'),K=require('./marathon8_deckkeys_20261029.cjs'),D=require('./marathon8_detector_20261029.cjs'),R=require('./related_text_models_20261025.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function deckCodec(k,input,decode=false){
 let deck=k.deck.slice(),result=[];
 for(const v of input){
  let a=v;
  if(decode){a=-1;for(let j=0;j<k.actions.length;j++){
   const site=k.family==='near_class'?k.read[j]:k.actions[j][0];
   if(deck[site]===v){if(a>=0)throw Error('ambiguous bank');a=j;}
  }if(a<0)throw Error('invalid deck symbol');}
  const perm=k.actions[a],symbol=k.family==='near_class'?deck[k.read[a]]:deck[perm[0]];
  result.push(decode?a:symbol);
  const next=[];for(let p=0;p<83;p++)next[p]=deck[perm[p]];deck=next;
 }
 return result;
}
function packet(q){
 const p=W.totalEye(q.trial,.6),key=K.makeKey(q.id==='m8'?8:'full',p.alphabet.length,q.trial),S=p.pt.map(s=>deckCodec(key,s));
 let roundtrip=0;S.forEach((s,i)=>{R.eq(deckCodec(key,s,true),p.pt[i]);roundtrip+=s.length;});
 if(q.id==='shuffled'){const r=R.A.rng(202610298501+q.trial*313);for(let i=0;i<9;i++)S[i]=R.shuffle(S[i],r);}
 const found=D.detect(S);return {...q,S,H:found.canonical,cuts:found.cuts,key_hash:sha(key),source_sha:sha(p.pt),roundtrip_characters:roundtrip,language:q.trial%9<3?'en':'fi',book:p.book};
}
function main(){const [src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');if(i%64===0)process.stderr.write(JSON.stringify({done:i,total:jobs.length})+'\n');}fs.closeSync(fd);
}
module.exports={deckCodec,packet};if(require.main===module)main();
