'use strict';
// Synthetic only. Existing canonical K0 sampler and codec used by 465/474.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'results/w1_e2_coset_global_completion_20261030');
const E=require('../results/marathon22_s2_late_returns_20261030/encoders.cjs');
const BASE=require('../results/marathon18_late_resync_20261029/encoders.cjs');
const TC=require('../results/key_source_two_lever_corner_20261030/tc109.cjs');
const BOOKS=require('./repetition_structure_20261029.cjs');
const R=require('./related_text_models_20261025.cjs');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const geometry=JSON.parse(fs.readFileSync(path.join(OUT,'GEOMETRY.json'))).passages;
function extract(S){return geometry.map(p=>{
 const m=new Map(),inv=new Map();
 for(let t=0;t<p.length;t++){
  const x=S[0][p.start+t],y=S[1][p.other_start+t];
  if((m.has(x)&&m.get(x)!==y)||(inv.has(y)&&inv.get(y)!==x))throw Error('not an isomorph');
  m.set(x,y);inv.set(y,x);
 }
 return [...m].sort((a,b)=>a[0]-b[0]);
});}
function k0(seed,language){
 const books=BOOKS.load().filter(b=>b.language===language),r=E.rng('step483',seed,language);
 for(let attempt=0;attempt<100000;attempt++){
  const book=books[r.below(books.length)],starts=[r.below(book.text.length-200),r.below(book.text.length-200)];
  const pt=[102,117].map((L,i)=>Array.from(book.text.slice(starts[i],starts[i]+L),x=>book.alphabet.indexOf(x)));
  // The four geometric alignments force one shared 25-character core,
  // with a three-character prefix and a separate two-character prefix.
  const core=pt[0].slice(31,56),pre3=pt[0].slice(28,31),pre2=pt[0].slice(59,61);
  pt[0].splice(61,25,...core);pt[1].splice(33,28,...pre3,...core);pt[1].splice(69,27,...pre2,...core);
  const trial=seed+attempt*1000003;
  const key=E.key('K0',BASE.key('RA12',TC.makeKey({m:16,level:3,trial,c:.015673386},book.alphabet.length),trial),trial);
  const S=pt.map(p=>E.codec(key,p).out),maps=extract(S);
  if(maps.some((m,i)=>m.length!==[20,21,22,20][i]))continue;
  S.forEach((s,i)=>{R.eq(E.codec(key,s,true).out,pt[i]);R.assert(s.every((x,t)=>!t||x!==s[t-1]));});
  for(const p of geometry)R.eq(pt[0].slice(p.start,p.end),pt[1].slice(p.other_start,p.other_end));
  const packet={maps,seed,language,attempts:attempt+1,book:book.book,starts,trial,
   verified_characters:219,geometry_exact:true,source_sha256:sha(JSON.stringify(pt)),cipher_sha256:sha(JSON.stringify(S)),key_sha256:sha(JSON.stringify(key))};
  if(process.env.NOITA483_AUDIT==='1')packet.physical_audit={pt,S,key};
  return packet;
 }throw Error('K0 generator 100000-attempt cap');
}
// Reuse the frozen fixed-support pairing kernel verbatim, with synthetic H.
// No MAPS.json is opened. All intersections of the supplied support sets persist.
const old=fs.readFileSync(path.join(ROOT,'scripts/passage_map_group_structure_20261029.cjs'),'utf8');
const kernel=old.slice(old.indexOf('for(let i=0;i<H.length;i++){const ys='),old.indexOf('emit(fd,h);}',old.indexOf('function random()')));
if(!kernel.startsWith('for(let i=0;i<H.length;i++)'))throw Error('support kernel extraction');
const permute=new Function('H','h','r','R',kernel+';return h;');
function support(packet,seed){
 const H=packet.maps.map(arrows=>({arrows})),h=H.map(x=>({...x}));
 const out=permute(H,h,E.rng('step483-support',seed),R).map(x=>x.arrows);
 out.forEach((m,i)=>{R.eq(m.map(x=>x[0]).sort((a,b)=>a-b),packet.maps[i].map(x=>x[0]).sort((a,b)=>a-b));R.eq(m.map(x=>x[1]).sort((a,b)=>a-b),packet.maps[i].map(x=>x[1]).sort((a,b)=>a-b));});
 return {maps:out,seed,prototype_seed:packet.seed,all_support_intersections_exact:true,kernel_sha256:sha(kernel)};
}
if(require.main===module){
 const [mode,seedArg,countArg,dst]=process.argv.slice(2),seed=+seedArg,count=+countArg,rows=[];
 for(let i=0;i<count;i++){
  const p=k0(seed+i,i%2?'fi':'en');rows.push({...p,arm:'K0'});
  if(mode==='both')rows.push({...support(p,seed+100000+i),arm:'SUPPORT'});
  if((i+1)%8===0)process.stderr.write(JSON.stringify({generated:i+1,total:count})+'\n');
 }
 fs.writeFileSync(dst,JSON.stringify(rows)+'\n',{flag:'wx'});
}
module.exports={extract,k0,support};
