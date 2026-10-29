'use strict';
const fs=require('fs'),E=require('./encoders.cjs'),ids=n=>Array.from({length:n},(_,i)=>i),ARMS=['LF4','K0','TC4','DP8','NT8','IP8'];
function assert(x,m){if(!x)throw Error(m);}
function eq(a,b){assert(JSON.stringify(a)===JSON.stringify(b),'equality');}
function words(A,L){return ids(A**L).map(k=>ids(L).map(()=>{let a=k%A;k=Math.floor(k/A);return a;}));}
function permutations(a){if(!a.length)return [[]];return a.flatMap((x,i)=>permutations(a.filter((_,j)=>j!==i)).map(p=>[x,...p]));}
function core(N,A,t){const r=E.rng('toy',t),F=ids(Math.ceil(N/2)),Z=ids(N).filter(x=>!F.includes(x)),R=ids(A),S=E.shuffle(ids(N),r),ps=ids(A).map(()=>ids(8).map(()=>{const pool=r.below(2)?F:Z,x=r.below(pool.length),y=r.below(pool.length-1);return [pool[x],pool[y>=x?y+1:y]];}));
 return {deck:E.shuffle(ids(N),r),read:R,S,regionF:F,regionN:Z,core_pairs:ps,actions:ps.map(p=>E.pull(N,p).map(x=>S[x]))};}
function iso(a,b){const f=new Map(),g=new Map();for(let i=0;i<a.length;i++){if(f.has(a[i])&&f.get(a[i])!==b[i]||g.has(b[i])&&g.get(b[i])!==a[i])return false;f.set(a[i],b[i]);g.set(b[i],a[i]);}return true;}
const out={status:'PASS',arms:{}},fd=fs.openSync(__dirname+'/generated/toy_paths.jsonl','wx');
for(const id of ARMS){
 let chars=0,randomCases=0;
 for(let t=0;t<120;t++){const [N,A]=[[6,2],[7,3],[9,4]][t%3],k=E.key(id,core(N,A,t),370000000+t),r=E.rng('toy-word',t),p=ids(80).map(()=>r.below(A)),z=E.codec(k,p),d=E.codec(k,z.out,true);eq(d.out,p);eq(E.codec(k,d.out).out,z.out);assert(z.out.every((a,t)=>!t||a!==z.out[t-1]),'double');
  fs.writeSync(fd,JSON.stringify({suite:'random',id,key:k,pt:p,ct:z.out,guards:z.guards,state:z.state})+'\n');randomCases++;chars+=p.length;
 }
 let covariancePaths=0,covarianceErrors=0,checks=0;const c=core(5,2,370000900),k=E.key(id,c,370000900);
 for(const sigma of permutations(ids(5)))for(const h of words(2,3))for(let last=-1;last<5;last++)for(const w of words(2,6)){
  const s={D:c.deck.slice(),h:id==='K0'?[]:h,last},t={D:c.deck.map(a=>sigma[a]),h:s.h.slice(),last:last<0?-1:sigma[last]},x=E.codec(k,w,false,s),y=E.codec(k,w,false,t);
  covariancePaths++;checks+=w.length;
  if(!iso(x.out,y.out)||x.out.some((a,i)=>sigma[a]!==y.out[i])||JSON.stringify(x.state.D.map(a=>sigma[a]))!==JSON.stringify(y.state.D)||sigma[x.state.last]!==y.state.last)covarianceErrors++;
 }
 let reachable=0,iso0=0,iso3=0;const kk=E.key(id,core(6,2,370000901),370000901);
 for(const p of words(2,2))for(const q of words(2,2))for(const w of words(2,8)){
  const a=E.codec(kk,p).state,b=E.codec(kk,q).state,x=E.codec(kk,w,false,a),y=E.codec(kk,w,false,b);reachable++;iso0+=iso(x.out,y.out);iso3+=iso(x.out.slice(3),y.out.slice(3));
  fs.writeSync(fd,JSON.stringify({suite:'reachable',id,key:kk,prefix_left:p,prefix_right:q,word:w,left:x.out,right:y.out,iso0:iso(x.out,y.out),iso3:iso(x.out.slice(3),y.out.slice(3))})+'\n');
 }
 out.arms[id]={random_cases:randomCases,roundtrip_characters:chars,conditional:{paths:covariancePaths,ticks:checks,errors:covarianceErrors,predicted_rate:1,observed_rate:(covariancePaths-covarianceErrors)/covariancePaths},reachable:{paths:reachable,iso0,iso3,rate0:iso0/reachable,rate3:iso3/reachable,premise:'Arbitrary reachable prefixes; no promise of covariance after3. Exact rates are fixed-key finite results.'},survives:!covarianceErrors};
 process.stderr.write(JSON.stringify({arm:id,...out.arms[id]})+'\n');
}
fs.closeSync(fd);fs.writeFileSync(__dirname+'/TOY.json',JSON.stringify(out,null,2)+'\n');
