// Independent block-null implementation. Does not import iteration59 sampler.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const R=require('./related_text_models_20261025.cjs'),D=require('./isomorph_selection_matched_20261028.cjs');
const ROOT=R.ROOT,OUT=path.join(ROOT,'results/selection_matched_families_20261028'),GEN=path.join(OUT,'generated');
const OPEN=[24,24,24,5,9,5,20,20,20],SEED=202610281942;
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const put=(p,x)=>fs.writeFileSync(p,JSON.stringify(x,null,2)+'\n',{flag:'wx'});
function clock(stage){const elapsed=(Date.now()-Date.parse('2026-10-28T19:42:56Z'))/1000;R.assert(elapsed<14400,'4h cap');let x={utc:new Date().toISOString(),stage,elapsed_awake_s:elapsed,remaining_s:14400-elapsed,clock:'conservative UTC on never-sleep Mac; Python monotonic checkpoints also recorded'};fs.appendFileSync(path.join(OUT,'CLOCK.jsonl'),JSON.stringify(x)+'\n');return x;}
function expected(h){return D.EXPECTED.some(([,i,a,j,b,L])=>h.i===i&&h.j===j&&h.start===a&&h.other_start===b&&h.length===L);}
function histogram(s){const c=new Int16Array(83);for(const x of s)c[x]++;return c;}
function masks(S){const fixed=S.map((s,i)=>s.map((_,t)=>t<=OPEN[i])),block=S.map(s=>s.map(()=>false));for(const [,i,a,j,b,L] of D.EXPECTED)for(let t=0;t<L;t++){block[i][a+t]=true;block[j][b+t]=true;}return {fixed,block};}
class Sampler {
 constructor(S,allowed,P,r){this.S=S;this.allowed=allowed;this.P=P.slice();this.inverse=Array(83);this.P.forEach((a,u)=>this.inverse[a]=u);this.r=r;this.accepted=0;this.proposals=0;this.m=masks(S);this.tot=S.map(histogram);}
 move(){this.proposals++;const r=this.r,A=this.allowed,P=this.P;
  if(r.below(16)!==0){const a=r.below(83),b=r.below(83),u=this.inverse[a],v=this.inverse[b];if(a!==b&&A[u][b]&&A[v][a]){P[u]=b;P[v]=a;this.inverse[a]=v;this.inverse[b]=u;this.accepted++;}return;}
  const n=2+r.below(82),us=R.sample(R.ids(83),n,r);for(let j=0;j<n;j++)if(!A[us[j]][P[us[(j+1)%n]]])return;
  const images=us.map(u=>P[u]);for(let j=0;j<n;j++){const a=images[(j+1)%n];P[us[j]]=a;this.inverse[a]=us[j];}this.accepted++;
 }
 advance(n){for(let q=0;q<n;q++)this.move();}
 draw(){const {S,P,m,tot,r}=this;let changed=0,attempts=0;
  const T=S.map((s,i)=>{const base=Array(s.length),free=[],remaining=Array.from(tot[i]);for(let t=0;t<s.length;t++){
    if(m.fixed[i][t]||m.block[i][t]){base[t]=m.fixed[i][t]?s[t]:P[s[t]];remaining[base[t]]--;if(m.block[i][t]&&base[t]!==s[t])changed++;}
    else free.push(t);
   }R.assert(remaining.every(x=>x>=0),'negative residual');const pool=[];remaining.forEach((n,a)=>{for(let q=0;q<n;q++)pool.push(a);});R.assert(pool.length===free.length);
   for(let a=0;a<100000;a++){attempts++;const v=R.shuffle(pool,r),out=base.slice();free.forEach((t,k)=>out[t]=v[k]);if(out.every((x,t)=>!t||x!==out[t-1]))return out;}throw Error('100000 no-double rejection cap');
  });
  R.eq(T.map(x=>Array.from(histogram(x))),S.map(x=>Array.from(histogram(x))));
  R.eq(T.flatMap((s,i)=>T.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
  for(const [,i,a,j,b,L]of D.EXPECTED)for(let t=0;t<L;t++){R.assert(T[i][a+t]===P[S[i][a+t]]);R.assert(T[j][b+t]===P[S[j][b+t]]);}
  return {S:T,changed,attempts};
 }
}
function stats(H){const ex=H.filter(h=>!expected(h)),pairs=new Map();for(let h of H){const key=h.i+','+h.j;if(!pairs.has(key))pairs.set(key,new Set());pairs.get(key).add(h.offset);}return {extra:ex.length,extra5:ex.filter(h=>h.strength>=5).length,max_offsets:Math.max(0,...Array.from(pairs.values(),s=>s.size)),total:H.length};}
function run(){const start=Date.now(),c=clock('stage1 before independent eight-chain sampler');const protocol=read(path.join(OUT,'PROTOCOL.json')),freeze=read(path.join(OUT,'FREEZE.json'));R.assert(sha(fs.readFileSync(path.join(OUT,'PROTOCOL.json')))===freeze.protocol_sha256);R.assert(sha(fs.readFileSync(path.join(ROOT,'scripts/isomorph_selection_matched_20261028.cjs')))===freeze.detector_sha256);
 const S=read(path.join(ROOT,'results/idea_marathon_5_20261028/generated/INPUT.json')),a=read(path.join(GEN,'NULL_STARTS.json')),file=path.join(GEN,'NULL_CHAINS.jsonl'),fd=fs.openSync(file,'wx'),checks=[],chains=[];
 for(let chain=0;chain<8;chain++){const r=R.A.rng(SEED+100000000+chain*1000003),sampler=new Sampler(S,a.allowed,a.starts[chain],r),ts=Date.now();sampler.advance(65536);let changed=[],extras=[],extra5=[],maxoffs=[];
  for(let draw=0;draw<2048;draw++){if(draw%128===0){R.assert((Date.now()-start)/1000<4500,'stage1 75min cap');clock('stage1 chain '+chain+' draw '+draw);console.log(JSON.stringify({chain,draw,elapsed_s:(Date.now()-start)/1000}));}sampler.advance(256);const p=sampler.draw(),H=D.detect(p.S).canonical,z=stats(H);fs.writeSync(fd,JSON.stringify({chain,draw,changed:p.changed,...z,attempts:p.attempts})+'\n');changed.push(p.changed);extras.push(z.extra);extra5.push(z.extra5);maxoffs.push(z.max_offsets);if(draw===0||draw===2047)checks.push({chain,draw,S:p.S,P:sampler.P.slice(),stats:z,changed:p.changed});}
  chains.push({chain,retained:2048,proposals:sampler.proposals,accepted:sampler.accepted,acceptance:sampler.accepted/sampler.proposals,elapsed_s:(Date.now()-ts)/1000,mean_changed:changed.reduce((a,b)=>a+b)/2048,mean_extra:extras.reduce((a,b)=>a+b)/2048,start:a.starts[chain],end:sampler.P.slice()});clock('stage1 chain '+chain+' checkpoint');
 }fs.closeSync(fd);put(path.join(GEN,'NULL_CHECKS.json'),checks);const bytes=fs.readFileSync(file);put(path.join(OUT,'NULL_COMPLETION.json'),{chains,N:16384,seconds:(Date.now()-start)/1000,stage1_start:c.utc,file:{path:path.relative(ROOT,file),bytes:bytes.length,sha256:sha(bytes)},independent_sampler_sha256:sha(fs.readFileSync(__filename)),old_sampler_imported:false,all_packet_checks:true,checkpoint:clock('stage1 sampling complete; diagnostics next')});
}
module.exports={Sampler,stats,masks,clock,sha,read,put};if(require.main===module)run();
