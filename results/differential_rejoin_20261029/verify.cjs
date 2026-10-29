'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),O=__dirname,G=O+'/generated';
const rawread=fs.readFileSync,rawwrite=fs.writeFileSync,reads=new Map();
fs.readFileSync=function(p,...a){const s=path.resolve(String(p));if(s.includes('/scratch/')||(/\/(raw|truth)\//.test(s)&&!s.endsWith('/data/raw/gutenberg_45046_finnish.txt'))||/\/data\/derived\/messages\.json$|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS.json$|\/Eye.json$|eye_packets\.jsonl$/.test(s))throw Error('forbidden read '+s);const b=rawread.call(this,p,...a);reads.set(s,{path:s,bytes:Buffer.byteLength(b),sha256:crypto.createHash('sha256').update(b).digest('hex')});return b;};
fs.writeFileSync=function(p,...a){const s=path.resolve(String(p));if(!s.startsWith(O+'/'))throw Error('write outside owned output '+s);return rawwrite.call(this,p,...a);};
process.env.NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle';
const proto=JSON.parse(fs.readFileSync(O+'/PROTOCOL.json'));
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
if(sha(fs.readFileSync(O+'/PROTOCOL.json'))!==fs.readFileSync(O+'/PROTOCOL.sha256','utf8').split(' ')[0])throw Error('protocol changed');
const K=require(ROOT+'/scripts/mixing_dial_flatness_20261029.cjs');
const C=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/card_redteam_20261029.cjs');
const W=require(ROOT+'/results/finite_m_refine_20261029/worker.cjs');
const R=require(ROOT+'/scripts/related_text_models_20261025.cjs');
const Q=require(ROOT+'/scripts/s2_robust_null_20261029.cjs');
const old=JSON.parse(fs.readFileSync(ROOT+'/results/finite_m_refine_20261029/PROTOCOL.json'));
function dump(n,x){fs.writeFileSync(O+'/'+n,JSON.stringify(x,null,2)+'\n',{flag:'wx'});}
function clock(stage){const elapsed=(Date.now()-Date.parse(proto.start_utc))/1000;const x={stage,utc:new Date().toISOString(),charged_seconds:elapsed};fs.appendFileSync(O+'/CLOCK.jsonl',JSON.stringify(x)+'\n');console.log(JSON.stringify(x));if(elapsed>=proto.cap_awake_seconds-900)throw Error('research cap/reserve');}
function rng(stage,id,stream){const mask=(1n<<64n)-1n;let mt=Array(312),at=312;mt[0]=BigInt('0x'+sha(JSON.stringify([104000000,stage,id,stream])).slice(0,16));for(let i=1;i<312;i++)mt[i]=(6364136223846793005n*(mt[i-1]^(mt[i-1]>>62n))+BigInt(i))&mask;function next(){if(at>=312){for(let i=0;i<312;i++){const x=(mt[i]&0xFFFFFFFF80000000n)|(mt[(i+1)%312]&0x7FFFFFFFn);mt[i]=mt[(i+156)%312]^(x>>1n)^((x&1n)?0xB5026F5AA96619E9n:0n);}at=0;}let x=mt[at++];x^=(x>>29n)&0x5555555555555555n;x^=(x<<17n)&0x71D67FFFEDA60000n;x^=(x<<37n)&0xFFF7EEE000000000n;x^=x>>43n;return x&mask;}return {below(n){return Number(next()%BigInt(n));}};}

const ids=n=>Array.from({length:n},(_,i)=>i);
function inv(p){let q=Array(p.length);p.forEach((v,i)=>q[v]=i);return q;}
function steps(k,a,b){let d=ids(83),patterns=[],supports=[];const ui=k.actions.map(inv);for(let t=0;t<a.length;t++){patterns.push(d[k.read[b[t]]]===k.read[a[t]]?1:0);d=k.actions[b[t]].map(j=>ui[a[t]][d[j]]);supports.push(d.reduce((s,v,i)=>s+(v!==i),0));}return {patterns,supports};}
function summaries(x){let s=x.slice().sort((a,b)=>a-b);return {min:s[0],q25:s[Math.floor(s.length*.25)],median:s[Math.floor(s.length*.5)],q75:s[Math.floor(s.length*.75)],max:s.at(-1),mean:x.reduce((a,b)=>a+b,0)/x.length,n:x.length};}
function rank(x){let o=ids(x.length).sort((i,j)=>x[i]-x[j]),r=[];for(let i=0;i<o.length;){let j=i+1;while(j<o.length&&x[o[i]]===x[o[j]])j++;for(let t=i;t<j;t++)r[o[t]]=(i+j-1)/2;i=j;}return r;}
function corr(x,y){let ax=x.reduce((a,b)=>a+b,0)/x.length,ay=y.reduce((a,b)=>a+b,0)/y.length,n=0,d=0,e=0;for(let i=0;i<x.length;i++){n+=(x[i]-ax)*(y[i]-ay);d+=(x[i]-ax)**2;e+=(y[i]-ay)**2;}return d&&e?n/Math.sqrt(d*e):null;}
function verify(){clock('stage1_before');let rows=[],all=0,doubles=0,roundtrip=0;const fd=fs.openSync(G+'/verification_pairs.jsonl','wx');
for(const [di,design] of ['m8','m12','N1'].entries()){
 clock('stage1_design_before_'+design);let good=0,chars=0,dist=Object.fromEntries([1,2,4,8].map(n=>[n,[]])),curve=Array(128).fill(0),density=[],single=[],supportInvariant=true;
 for(let i=0;i<1000;i++){
  const trial=104000000+di*10000+i,A=i%2?30:27,r=rng('verify',trial,'plain');
  const ms=old.frequency_rankings[A===27?'en':'fi'].sizes.N1;
  const k=design==='N1'?W.perLetterKey(ms,A,trial):K.makeKey(+design.slice(1),A,trial);
  const a=ids(192).map(()=>r.below(A)),b=a.slice();let edits=[];
  // First edit24; additional edits32,40,... leave128 following shared symbols.
  for(let j=0;j<8;j++){const at=24+j*4;let v=r.below(A-1);if(v>=a[at])v++;edits.push({at,value:v});}
  const ne=[1,2,4,8][i%4];for(let j=0;j<ne;j++)b[edits[j].at]=edits[j].value;
  const ca=C.deckCodec(k,a),cb=C.deckCodec(k,b),z=steps(k,a,b);
  const actual=ca.map((v,t)=>+(v===cb[t]));const ok=JSON.stringify(actual)===JSON.stringify(z.patterns);if(ok)good++;else throw Error('difference law mismatch '+design+':'+i);
  R.eq(C.deckCodec(k,ca,true),a);R.eq(C.deckCodec(k,cb,true),b);roundtrip+=384;
  doubles+=ca.slice(1).filter((v,t)=>v===ca[t]).length+cb.slice(1).filter((v,t)=>v===cb[t]).length;
  for(const e of [1,2,4,8]){const v=a.slice();for(let j=0;j<e;j++)v[edits[j].at]=edits[j].value;const zz=steps(k,a,v);dist[e].push(zz.supports[edits[e-1].at]);if(e===1){for(let l=1;l<=128;l++)curve[l-1]+=zz.patterns[24+l];const s=zz.supports[24],rate=zz.patterns.slice(25,153).reduce((a,b)=>a+b,0)/128;single.push([s,83*(1-rate)]);supportInvariant&&=zz.supports.slice(24).every(v=>v===s);}}
  const last=edits[ne-1].at,s=z.supports[last],rate=z.patterns.slice(last+1,last+129).reduce((a,b)=>a+b,0)/128;density.push([s,83*(1-rate)]);
  fs.writeSync(fd,JSON.stringify({design,trial,A,key:k,pt:[a,b],ct:[ca,cb],edits:edits.slice(0,ne),patterns:actual})+'\n');chars+=192;
 }
 const bins=ids(8).map(j=>curve.slice(j*16,(j+1)*16).reduce((a,b)=>a+b,0)/16000);
 const xx=ids(128),yy=curve.map(v=>v/1000),xm=63.5,ym=yy.reduce((a,b)=>a+b,0)/128;
 const slope=xx.reduce((s,x,i)=>s+(x-xm)*(yy[i]-ym),0)/xx.reduce((s,x)=>s+(x-xm)**2,0);
 function accuracy(p){return {spearman:corr(rank(p.map(v=>v[0])),rank(p.map(v=>v[1]))),median_absolute_error_cards:summaries(p.map(v=>Math.abs(v[0]-v[1]))).median,n:p.length};}
 rows.push({design,pairs:1000,exact_pairs:good,aligned_positions:chars,support:Object.fromEntries(Object.entries(dist).map(([e,x])=>[e,summaries(x)])),support_invariant_after_single_edit:supportInvariant,lag_rates:yy,lag_16_bins:bins,lag_slope_per_position:slope,lag_first_last_bin_difference:bins.at(-1)-bins[0],uniform_site_rate:1-dist[1].reduce((a,b)=>a+b,0)/1000/83,density_single:accuracy(single),density_mixed:accuracy(density)});all+=good;clock('stage1_design_checkpoint_'+design);
}
fs.closeSync(fd);dump('VERIFY.json',{pass:all===3000&&doubles===0,pairs:all,rows,roundtrip_characters:roundtrip,doubles,scope:'1000random pairs per design; four deterministic edit-count diagnostic continuations per pair; actual historical factory and step82physical codec'});clock('stage1_after');}
function recordedSwaps(trial,A,k){const F=require(ROOT+'/scripts/family_discrimination_20261027.cjs'),r=R.A.rng(202610290543+400000000+trial*109),base=F.key('cycle83_swap1_100',A,r,{alphabet:'x'.repeat(A)}),swaps=[];R.eq(base.deck,k.deck);R.eq(base.S,k.S);R.eq(base.read,k.read);for(let a=0;a<A;a++){let T,es;do{T=ids(83);es=[];for(let j=0;j<8;j++){const x=r.below(83);let y=r.below(82);if(y>=x)y++;[T[x],T[y]]=[T[y],T[x]];es.push([x,y]);}}while(base.read.some(p=>base.S[T[p]]===base.read[a]));R.eq(T.map(p=>base.S[p]),k.actions[a]);swaps.push(es);}return swaps;}
function plants(){clock('stage3_generate_before');const trials=[],counts={en:0,fi:0};for(let t=104100000;trials.length<8;t++){const lang=t%9<3?'en':'fi';if(lang!==proto.stage3.language_order[trials.length]||counts[lang]>=4)continue;trials.push(t);counts[lang]++;}
 const f=fs.openSync(G+'/plants.jsonl','wx');for(let i=0;i<trials.length;i++){const trial=trials[i],p=Q.source(trial,'A'),k=K.makeKey(8,p.alphabet.length,trial),ct=p.pt.map(x=>C.deckCodec(k,x));for(let j=0;j<9;j++){R.eq(C.deckCodec(k,ct[j],true),p.pt[j]);R.assert(ct[j].slice(1).every((v,t)=>v!==ct[j][t]),'double');}R.eq(p.pt.flatMap((a,i)=>p.pt.slice(i+1).map(b=>R.lcp(a,b))),R.PREFIX);const true_swaps=recordedSwaps(trial,p.alphabet.length,k);const z={i,trial,true_swaps,book:p.book,language:trial%9<3?'en':'fi',alphabet:p.alphabet,key:k,pt:p.pt,ct};fs.writeSync(f,JSON.stringify(z)+'\n');}fs.closeSync(f);dump('PLANT_VALIDATION.json',{plants:8,roundtrip_characters:8*1027,doubles:0,trials,language_counts:counts,opening_tree_exact:true});clock('stage3_generate_after');}
const mode=process.argv[2];if(mode==='verify')verify();else if(mode==='plants')plants();else throw Error('mode');
dump(mode==='verify'?'VERIFY_IO.json':'PLANT_IO.json',{files:[...reads.values()].sort((a,b)=>a.path.localeCompare(b.path)),forbidden_reads:0,owned_write_root:O});
