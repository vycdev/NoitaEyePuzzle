'use strict';
// Synthetic only; the sole entry point generates one selected group per invocation.
const fs=require('fs'),path=require('path'),crypto=require('crypto'),assert=require('assert');
const own=__dirname,root=path.resolve(own,'../..'),pins=JSON.parse(fs.readFileSync(path.join(own,'PINS.json'))).pins;
const hash=x=>crypto.createHash('sha256').update(x).digest('hex');
for(const p of pins){const bytes=fs.readFileSync(path.join(root,p.path));assert.strictEqual(bytes.length,p.size);assert.strictEqual(hash(bytes),p.sha256)}
const allowed=new Set(pins.map(p=>path.resolve(root,p.path)));
for(const f of ['source_replay.cjs','physical_replay.cjs'])allowed.add(path.join(own,f));
const read=fs.readFileSync;fs.readFileSync=function(p,...a){if(typeof p==='string'||Buffer.isBuffer(p)||p instanceof URL){let f=path.resolve(p.toString()),other='/Users/vycdev/code/NoitaEyePuzzle/';if(f.startsWith(other)){
 let rel=f.slice(other.length),entry=pins.find(x=>x.path===rel);if(!entry)throw Error('outside allowlist '+f);const b=read.call(this,f);assert.strictEqual(hash(b),entry.sha256);f=path.join(root,rel);
 }if(!allowed.has(f))throw Error('outside allowlist '+f)}else throw Error('non-path read is forbidden');return read.call(this,p,...a)};
const {reconstruct}=require('./source_replay.cjs'),{replay}=require('./physical_replay.cjs');
const LF=require('../lf_family_joint_card_20261029/encoders.cjs'),SP=require('../sparse_delay_chart_20261029/encoders.cjs');
const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),jhash=x=>hash(JSON.stringify(x));
function provenance(a,b){if(!a&&!b)return 'background';if(!a||!b)return 'one_copied';return equal(a,b)?'copied_aligned':'copied_misaligned'}
function suffix(a,b){let k=0;while(k<3&&k<a.length&&k<b.length&&a[a.length-k-1]===b[b.length-k-1])k++;return k}
function relative(a,b){const inv=[];a.forEach((v,i)=>inv[v]=i);return b.map(v=>inv[v])}
function armEvent(s,t){const rel=relative(s.deck,t.deck),r=s.output===t.output,h=equal(s.history,t.history),d=equal(s.deck,t.deck),prev=s.previous===t.previous;
 const histR2=r&&d&&h,strict=histR2&&prev,reader=s.effective===t.effective;
 if(r)assert.strictEqual(rel[t.effective],s.effective);
 return {returned:r,relation:!r?'absent':strict?'R2':reader?'R3':'different_reader',historical_R2:histR2,reader_equal:reader,raw_equal:s.raw===t.raw,history_equal:h,previous_equal:prev,depth:suffix(s.history,t.history),fixed:rel.filter((v,i)=>v===i).length,support_hash:jhash(rel.map((v,i)=>v===i?0:1)),relative_hash:jhash(rel)};
}
function classify(src,arms){
 const pairs=[],opps=[],direct={K0:0,LF4:0},e8={K0:0,LF4:0};
 for(let i=0;i<src.pt.length;i++)for(let j=i+1;j<src.pt.length;j++){
  const n=Math.min(src.pt[i].length,src.pt[j].length),d={};
  for(const name of ['K0','LF4']){const x=arms[name][i].output,y=arms[name][j].output;let k=0;while(k<n&&x[k]===y[k])k++;d[name]=k<n&&k>0?k:null}
  pairs.push({i,j,length:n,divergence:d});
  const starts=Object.values(d).filter(x=>x!==null).map(x=>x+1);if(!starts.length)continue;
  for(let t=Math.min(...starts);t<n;t++){
   const ev={};let present=false;for(const name of ['K0','LF4']){const lag=d[name]===null?null:t-d[name],eligible=lag!==null&&lag>=1&&lag<=32;
    if(eligible){present=true;const a=arms[name][i].states[t],b=arms[name][j].states[t],z=armEvent(a,b);ev[name]={eligible,lag,...z};direct[name]+=z.returned;e8[name]+=z.returned&&lag<=8}
    else ev[name]={eligible:false,lag,returned:false,relation:'absent'};
   }if(!present)continue;
   const left=src.copy[i][t],right=src.copy[j][t],copyClass=provenance(left,right);
   opps.push({i,j,t,copyClass,copy:[left,right],arms:ev});
  }
 }
 return {pairs,opps,direct,e8};
}
function build(id){
 const src=reconstruct(id),keys={K0:LF.key('K0',src.oracle_key,id),LF4:LF.key('LF4',src.oracle_key,id)};
 assert(equal(keys.K0.deck,keys.LF4.deck));assert(equal(keys.K0.read,keys.LF4.read));assert(equal(keys.K0.actions,keys.LF4.actions));
 const arms={};for(const name of ['K0','LF4']){const k=keys[name],engine=name==='K0'?SP.engine(k):LF.engine(k);arms[name]=src.pt.map(pt=>{
  const a=replay(k,pt,false),b=replay(k,a.output,true);assert(equal(b.output,pt));assert(equal(a.states,b.states));assert(equal(engine.codec(pt).out,a.output));assert(equal(engine.codec(a.output,true).out,pt));return a;
 });}
 for(let b=0;b<src.pt.length;b++)for(let t=0;t<src.pt[b].length;t++)assert(equal(arms.K0[b].states[t].deck,arms.LF4[b].states[t].deck));
 const census=classify(src,arms);
 for(const o of census.opps)if(o.arms.K0.eligible&&o.arms.LF4.eligible){assert.strictEqual(o.arms.K0.relative_hash,o.arms.LF4.relative_hash);assert.strictEqual(o.arms.K0.support_hash,o.arms.LF4.support_hash)}
 return {id,language:id%9<3?'en':'fi',book:src.book,source:src,keys,arms,census};
}
module.exports={classify,provenance,armEvent};
if(require.main===module){const id=Number(process.argv[2]);if(!Number.isSafeInteger(id)||id<361000000||id>=362000000)throw Error('invalid trial');process.stdout.write(JSON.stringify(build(id))+'\n');}
