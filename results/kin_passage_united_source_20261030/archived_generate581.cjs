'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const P=__dirname,F=P+'/generated/factory',dir=F+'/results/k0_source_s2_matched_ladder_20261030';
process.env.NOITA_DATA_ROOT=F;process.env.EDIT_NAMESPACE='271000000';
const SOURCE=require(dir+'/source.cjs'),TC=require(dir+'/tc109.cjs'),E=require(dir+'/encoders.cjs'),BASE=require(F+'/results/marathon18_late_resync_20261029/encoders.cjs');
const LF=require('./encoders581.cjs');
const BOOKS=require(F+'/scripts/repetition_structure_20261029.cjs'),D=require(F+'/scripts/marathon8b_detector_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function rng(tag){let c=0,buf=Buffer.alloc(0),p=0;return n=>{let x,lim=Math.floor(4294967296/n)*n;do{if(p+4>buf.length){buf=crypto.createHash('sha256').update('581000000:'+tag+':'+c++).digest();p=0;}x=buf.readUInt32LE(p);p+=4;}while(x>=lim);return x%n;};}
const copy=a=>a.map(x=>x.slice());
function fragment(b,n,r){const at=r(b.text.length-n+1);return {at,tokens:Array.from(b.text.slice(at,at+n),c=>b.alphabet.indexOf(c))};}
function edit(pt,i,j,at,n,b,r,other){
 let f;for(let tries=0;tries<100000;tries++){
  f=fragment(b,n,r);if(f.tokens.every((v,k)=>v!==pt[i][at+k])&&(other===null||f.tokens[0]!==pt[other][at])){for(let k=0;k<n;k++)pt[j][at+k]=f.tokens[k];return f;}
 }throw Error('edit rejection cap');
}
function kin(p,b,t,L){const z=copy(p),r=rng('kin:'+t);const e1=edit(z,0,1,24,4,b,r,2);
 for(let k=28;k<32;k++)z[1][k]=z[0][k];
 const e2=edit(z,0,1,32,4,b,r,null);
 for(let k=36;k<49;k++)z[1][k]=z[0][k];
 const e3=edit(z,6,8,20,L,b,r,7);
 for(let k=20+L;k<=52;k++)z[8][k]=z[6][k];
 return {pt:z,edits:[e1,e2,e3].map(f=>({at:f.at,length:f.tokens.length}))};}
function intended(p,L){
 const check=(i,j,a,b,eq)=>{for(let k=a;k<b;k++)if((p[i][k]===p[j][k])!==eq)throw Error('kin span '+[i,j,k,eq]);};
 check(0,1,0,24,true);check(0,1,24,28,false);check(0,1,28,32,true);check(0,1,32,36,false);check(0,1,36,49,true);
 check(6,8,0,20,true);check(6,8,20,20+L,false);check(6,8,20+L,53,true);return true;
}
function passages(pt,b,t,which,layout){
 const z=copy(pt),r=rng('passages:'+t+':'+which),lengths=pt.map(x=>x.length),base=lengths.map((_,i)=>lengths.slice(0,i).reduce((a,b)=>a+b,0));
 const protectedSite=(i,k)=>k<25||(i===0||i===1)&&k>=24&&k<49||(i===6||i===8)&&k>=20&&k<53;
 const entries=layout.map(e=>({...e}));
 if(which==='S')for(const e of entries){e.i=r(9);e.j=r(8);if(e.j>=e.i)e.j++;if(e.i>e.j)[e.i,e.j]=[e.j,e.i];e.start=25+r(lengths[e.i]-25-e.length+1);e.other_start=25+r(lengths[e.j]-25-e.length+1);}
 const parent=Array.from({length:base.at(-1)+lengths.at(-1)},(_,i)=>i),root=x=>{while(parent[x]!==x){parent[x]=parent[parent[x]];x=parent[x];}return x;};
 const receipts=[];
 for(const e of entries){let clipped=0;for(let k=0;k<e.length;k++){
  const a=e.start+k,c=e.other_start+k;
  if(protectedSite(e.i,a)||protectedSite(e.j,c)){clipped++;continue;}
  parent[root(base[e.j]+c)]=root(base[e.i]+a);
 }receipts.push({...e,clipped_links:clipped,retained_links:e.length-clipped});}
 // Overlap-consistent copying: assign each equality component from the first
 // fresh same-book passage fragment visiting it. Later overlaps inherit tokens.
 const values=new Map(),used=new Set(),fragments=[];
 for(const e of entries){const f=fragment(b,e.length,r);fragments.push(f.at);
  for(let k=0;k<e.length;k++){const a=e.start+k,c=e.other_start+k;if(protectedSite(e.i,a)||protectedSite(e.j,c))continue;
   for(const [i,q] of [[e.i,a],[e.j,c]]){const v=base[i]+q,rt=root(v);used.add(v);if(!values.has(rt))values.set(rt,f.tokens[k]);}
  }
 }
 for(let i=0;i<9;i++)for(let k=0;k<z[i].length;k++)if(used.has(base[i]+k))z[i][k]=values.get(root(base[i]+k));
 for(const e of entries)for(let k=0;k<e.length;k++)if(!protectedSite(e.i,e.start+k)&&!protectedSite(e.j,e.other_start+k)&&z[e.i][e.start+k]!==z[e.j][e.other_start+k])throw Error('passage copy');
 return {pt:z,placement:receipts,fragments,overlap_law:'first visiting fragment supplies each union component; overlaps inherit'};
}
function key(t,A,id){return (id==='TC6'?LF:E).key(id,BASE.key('RA12',TC.makeKey({m:16,level:3,trial:t,c:.015673386},A),t),t);}
function encode(pt,k){const codec=k.id==='TC6'?LF.codec:E.codec;return pt.map(p=>{const z=codec(k,p);if(JSON.stringify(codec(k,z.out,true).out)!==JSON.stringify(p))throw Error('roundtrip');if(z.out.some((v,i)=>i&&v===z.out[i-1]))throw Error('double');return z.out;});}
function main(){const [mode,jobfile,outfile]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(jobfile)),fd=fs.openSync(outfile,'wx'),layout=JSON.parse(fs.readFileSync(P+'/LAYOUT.json')).entries;
 for(const q of jobs){if(Date.now()>Date.parse('2026-10-30T10:42:54Z'))throw Error('deadline');const t=q.trial,base=SOURCE.editedSource({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386}),b=BOOKS.load()[t%9];
  if(mode==='calibration'){const pp=copy(base.pt),r=rng('calibration:'+t);edit(pp,6,8,20,q.L,b,r,7);for(let k=20+q.L;k<=52;k++)pp[8][k]=pp[6][k];const k=key(t,base.alphabet.length,'K0'),S=encode([pp[6],pp[8]],k);let hits=0;for(let k=21;k<=52;k++)hits+=S[0][k]===S[1][k];fs.writeSync(fd,JSON.stringify({...q,hits,book:base.book,language:t%9<3?'en':'fi'})+'\n');continue;}
  const r=rng('indep:'+t),starts=[],indep=base.pt.map(p=>{const f=fragment(b,p.length-25,r);starts.push(f.at);return p.slice(0,25).concat(f.tokens);}),kn=kin(indep,b,t,q.L);
  const arms={NAT:{pt:base.pt},INDEP:{pt:indep,starts},KIN:kn,'KINP-E':passages(kn.pt,b,t,'E',layout),'KINP-S':passages(kn.pt,b,t,'S',layout)};
  for(const [arm,p] of Object.entries(arms)){
   if(arm.startsWith('KIN'))intended(p.pt,q.L);
   for(const family of q.families){const k=key(t,base.alphabet.length,family==='K0'?'K0':'TC6'),S=encode(p.pt,k);fs.writeSync(fd,JSON.stringify({trial:t,cohort:q.cohort,family,arm,language:t%9<3?'en':'fi',book:base.book,pt:p.pt,key:k,S,H:D.detect(S).canonical,source_hash:sha(p.pt),key_hash:sha(k),kin_audit:arm.startsWith('KIN'),placement:p.placement||[],fragments:p.fragments||[],edits:p.edits||[],starts:p.starts||[]})+'\n');}
  }
 }fs.closeSync(fd);
}
if(require.main===module)main();
module.exports={kin,intended,passages};
