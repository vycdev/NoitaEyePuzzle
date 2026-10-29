'use strict';
// Post-confirmation independent key reconstruction. This does not retroactively repair the precheck.
const fs=require('fs'),crypto=require('crypto'),assert=require('assert');
const R=require('/Users/vycdev/code/NoitaEyePuzzle-lane4/scripts/related_text_models_20261025.cjs');
const K=require('/Users/vycdev/code/NoitaEyePuzzle-lane4/scripts/mixing_dial_flatness_20261029.cjs');
const seq=n=>Array.from({length:n},(_,i)=>i);
function random(trial){let s=crypto.createHash('sha256').update(JSON.stringify([135000000,'candidate-key','O3',trial])).digest().readUInt32LE(0);return R.A.rng(s);}
function permute(input,r){const out=[...input];for(let n=out.length;n>1;n--){const j=r.below(n),t=out[n-1];out[n-1]=out[j];out[j]=t;}return out;}
function invert(n){for(let j=1;j<41;j++)if((n*j)%41===1)return j;throw Error('zero inverse');}
function actions(trial,A,mean){
 const r=random(trial),universe=seq(83),read=K.makeKey(16,A,trial).read.slice();
 const F=read.concat(permute(universe.filter(i=>!read.includes(i)),r).slice(0,41-A));const N=universe.filter(i=>!F.includes(i));
 const favorites=permute(universe,r).slice(0,41), nonfavorite=universe.filter(i=>!favorites.includes(i)),deck=Array(83);
 let arranged=permute(F,r);for(let i=0;i<41;i++)deck[arranged[i]]=favorites[i];arranged=permute(N,r);for(let i=0;i<42;i++)deck[arranged[i]]=nonfavorite[i];
 const S=Array(83),sf=permute(F,r),sn=permute(N,r);for(let i=0;i<41;i++)S[F[i]]=sf[i];for(let i=0;i<42;i++)S[N[i]]=sn[i];
 // Original law consumes a portal draw even for O3, although it is not used.
 r.below(41);r.below(42);
 let all=[], attempts=[],crosses=[];
 for(let letter=0;letter<A;letter++){
  let tries=0, action,k;
  do {
   if(++tries>10000)throw Error('legality cap');
   const alpha=1+r.below(40),beta=r.below(41);let m;
   do {m=[r.below(41),r.below(41),r.below(41),r.below(41)];}while(((m[0]*m[3]-m[1]*m[2])%41+41)%41===0);
   const [a,b,c,d]=m,within=Array(83);
   for(let x=0;x<41;x++)within[F[x]]=F[(alpha*x+beta)%41];
   for(let x=0;x<42;x++){
    let y;if(x===41)y=c? a*invert(c)%41:41;else {const den=(c*x+d)%41;y=den?(a*x+b)*invert(den)%41:41;}within[N[x]]=N[y];
   }
   k=Math.floor(mean)+(r.below(1000000000)/1000000000<mean%1?1:0);
   const f=permute(F,r),n=permute(N,r),cross=seq(83);for(let j=0;j<k;j++){cross[f[j]]=n[j];cross[n[j]]=f[j];}
   action=within.map(site=>S[cross[site]]);
  }while(read.some(site=>action[site]===read[letter]));
  assert.deepStrictEqual([...action].sort((a,b)=>a-b),seq(83));all.push(action);attempts.push(tries);crosses.push(k);
 }
 return {family:'near_class',declared_family:'O3',deck,read,actions:all,S,favorites,regionF:F,regionN:N,attempts,crosses,portal:null};
}
const file=process.argv[2];let checked=0;for(const line of fs.readFileSync(file,'utf8').trim().split('\n')){const q=JSON.parse(line);if(q.id!=='O3')continue;assert.deepStrictEqual(actions(q.trial,q.key.read.length,q.cross_mean),q.key);checked++;}console.log(JSON.stringify({status:'PASS',cases:checked,scope:'post-confirmation independent O3 key reconstruction; no new draws; cannot repair initial precheck'}));
