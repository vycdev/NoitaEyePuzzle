'use strict';
// Four new, causal, supplied-key machines. No data reads.
const crypto=require('crypto');
const ids=n=>Array.from({length:n},(_,i)=>i);
function rng(...x){let s=crypto.createHash('sha256').update(JSON.stringify([180000000,...x])).digest().readUInt32LE(0);return {below(n){s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return Math.floor(((t^t>>>14)>>>0)/4294967296*n);}};}
function shuffle(a,r){a=a.slice();for(let i=a.length-1;i>0;i--){const j=r.below(i+1);[a[i],a[j]]=[a[j],a[i]];}return a;}
function key(id,base,trial){
 if(id==='WH8'){const k=key('WH2',base,trial);return {...k,id,restore_sites:k.guard_order.filter(p=>k.F.includes(p)).slice(0,8).sort((a,b)=>a-b)};}
 const r=rng('encoder-key',id,trial),k={id,deck:base.deck,read:base.read,actions:base.actions,S:base.S,F:base.regionF,N:base.regionN,pairs:base.pairs,space:base.read.length-1};
 // The temporary bank guard substitutes a nonreader; it never mutates stored deck.
 k.guard_order=shuffle(ids(83),r);
 if(id==='ER3'){
  k.charge=k.read.map(()=>[-1,-1,0,2][r.below(4)]);
  k.frames=ids(7).map(()=>{const z=ids(83),p=shuffle(k.F,r);k.F.forEach((v,i)=>z[v]=p[i]);return z;});
 }
 if(id==='VR')k.ttl=k.read.map(()=>6+Math.max(r.below(25),r.below(25)));
 if(id==='WH2')k.parities=[r.below(2),r.below(2)];
 if(id==='MIN8')k.bigram_hash=k.read.map(()=>k.read.map(()=>r.below(2147483647)));
 return k;
}
function shuffled(k,trial){
 const pi=shuffle(ids(k.read.length),rng('alphabet-key-shuffle',trial));
 const z={...k,read:pi.map(i=>k.read[i]),actions:pi.map(i=>k.actions[i]),pairs:pi.map(i=>k.pairs[i]),space:pi.indexOf(k.space),shuffle_pi:pi};
 if(k.charge)z.charge=pi.map(i=>k.charge[i]);if(k.ttl)z.ttl=pi.map(i=>k.ttl[i]);
 if(k.bigram_hash)z.bigram_hash=pi.map(i=>pi.map(j=>k.bigram_hash[i][j]));return z;
}
function codec(k,input,decode=false,trace=false){
 let deck=k.deck.slice(),reference=k.deck.slice(),level=0,wordlen=0,previousWord=-1,lastReset=-8,prevToken=-1,lastFace=-1,guards=0,resets=0,expiries=0,restorationSwaps=0;
 const pending=[],hashes=[],out=[],states=[],after=[];
 for(let t=0;t<input.length;t++){
  if(k.id==='VR'){
   // Transport each surviving action into the current absolute-clock frame.
   // Compute history with common S at every past tick, replacing S by U_a
   // only where that event is still live at t. This is an exact finite codec.
   deck=k.deck.slice();let j=0;
   for(let u=0;u<t;u++){const e=pending[j];if(e&&e.at===u){deck=k.actions[e.a].map(p=>deck[p]);j++;}else deck=k.S.map(p=>deck[p]);}
  }
  let sites=k.read.slice();if(k.id==='ER3')sites=sites.map(p=>k.frames[level][p]);
  const ban=deck.indexOf(lastFace),where=sites.indexOf(ban);
  if(where>=0){const replacement=k.guard_order.find(p=>!sites.includes(p)&&deck[p]!==lastFace);sites[where]=replacement;guards++;}
  const a=decode?sites.findIndex(p=>deck[p]===input[t]):input[t];if(a<0||a>=k.read.length)throw Error('decode');const c=deck[sites[a]];
  if(c===lastFace)throw Error('double');if(trace)states.push({t,a,c,sites:sites.slice(),deck:deck.slice(),reference:reference.slice(),level,wordlen,previousWord,lastReset,prevToken,lastFace,pending:pending.map(e=>({...e})),hashes:hashes.slice()});
  out.push(decode?a:c);reference=k.S.map(p=>reference[p]);
  if(k.id==='ER3'){deck=k.actions[a].map(p=>deck[p]);level=Math.max(0,Math.min(6,level+k.charge[a]));}
  if(k.id==='VR'){
   pending.push({at:t,a,until:t+k.ttl[a]+1});
   // Event u affects pre-emission times u+1 through u+ttl[a].
   for(let j=pending.length-1;j>=0;j--)if(pending[j].until<=t+1){pending.splice(j,1);expiries++;}
  }
  if(k.id==='WH2'||k.id==='WH8'){
   deck=k.actions[a].map(p=>deck[p]);
   if(a===k.space){if(previousWord===k.parities[0]&&wordlen%2===k.parities[1]&&t+1-lastReset>=8){if(k.id==='WH8')restorationSwaps+=restore(deck,reference,k.restore_sites).length;else deck=reference.slice();lastReset=t+1;resets++;}previousWord=wordlen%2;wordlen=0;}else wordlen++;
  }
  if(k.id==='MIN8'){
   deck=k.actions[a].map(p=>deck[p]);
   if(prevToken>=0){hashes.push(k.bigram_hash[prevToken][a]);if(hashes.length>8)hashes.shift();if(hashes.length===8&&hashes.indexOf(Math.min(...hashes))===7){deck=reference.slice();resets++;}}
  }
  prevToken=a;lastFace=c;if(trace)after.push({t,deck:deck.slice(),reference:reference.slice(),wordlen,previousWord,lastReset,resets});
 }
 return {out,guards,resets,expiries,restorationSwaps,...(trace?{states,after}:{})};
}
// Ascending target sites, inverse positions refreshed after each transposition.
function restore(deck,reference,sites){
 const inverse=[];deck.forEach((c,p)=>inverse[c]=p);const swaps=[];
 for(const p of sites){const q=inverse[reference[p]],a=deck[p],b=deck[q];
  if(p!==q){[deck[p],deck[q]]=[b,a];inverse[a]=q;inverse[b]=p;swaps.push([p,q]);}}
 return swaps;
}
module.exports={rng,shuffle,ids,key,shuffled,codec,restore};
