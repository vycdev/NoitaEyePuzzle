'use strict';
const fs=require('fs'),W=require('./worker621.cjs'),M=W.M,F=W.F;
const assert=(x,s)=>{if(!x)throw Error(s);},same=W.same;
const ids=F.ids;
function validateRail(k){for(const ps of k.tapes){assert(ps.length===k.dose,'dose');assert(new Set(ps.flat()).size===2*k.dose,'disjoint');assert(ps.every(([x,y])=>k.rail.includes(x)===k.rail.includes(y)),'wrong rail allocation');assert(ps.filter(p=>k.rail.includes(p[0])).length===Math.round(20*k.dose/41),'allocation');}for(const U of k.actions)assert(k.rail.every(p=>!k.rail.includes(U[p])),'bank');}
const receipt={expected:'zero bank/covariance/nesting errors; both611 fixture output identities exact; three deliberate mutations rejected',bank_actions:0,covariant_ticks:0,nested_comparisons:0,fixture_identities:[],mutations:[]};
for(const A of [27,30])for(const d of [0,2,3]){
 const core={deck:ids(83)};let prev;
 for(const k of [2,4,6,8,12,16,24,32,41]){
  const z=W.key(`R_${k}_${d}`,core,A,632000101);validateRail(z);receipt.bank_actions+=A;
  if(prev)for(let a=0;a<A;a++){assert(same(prev.tapes[a],z.tapes[a].slice(0,prev.dose)),'nested');receipt.nested_comparisons++;}prev=z;
  if([2,8,41].includes(k)){
   let L=M.codec(z,[0,1,2,3]).state,R=M.codec(z,[0,2,1,4]).state;
   for(let j=0;j<d;j++){L=M.tick(z,L,(j+5)%A).state;R=M.tick(z,R,(j+5)%A).state;}
   assert(same(L.q,R.q),'flush');let sigma=ids(83);for(let i=0;i<83;i++)sigma[L.D[i]]=R.D[i];
   for(let j=0;j<40;j++){let x=M.tick(z,L,(j*7+6)%A),y=M.tick(z,R,(j*7+6)%A);assert(y.value===sigma[x.value],'covariant output');L=x.state;R=y.state;assert(L.D.every((v,i)=>R.D[i]===sigma[v]),'covariant deck');receipt.covariant_ticks++;}
  }
 }
}
const fixture=fs.readFileSync(__dirname+'/generated/authenticated_fixture/packets.jsonl','utf8').trim().split('\n').map(JSON.parse),k0=fixture.find(x=>x.id==='K0'),snd=fixture.find(x=>x.id==='SND_0'),core=k0.key;
for(const [id,p]of [['R_41_0',snd],['G_8',k0]]){
 const k=W.key(id,core,core.read.length,p.trial),S=p.pt.map(s=>M.codec(k,s).out);assert(same(S,p.S),'fixture '+id);receipt.fixture_identities.push({id,reference:p.id,trial:p.trial,characters:S.flat().length,byte_identical:true});
}
for(const dose of [16,24,32,41]){const k=W.key('G_'+dose,core,core.read.length,k0.trial);for(let a=0;a<k.read.length;a++){assert(same(k.tapes[a].slice(0,8),core.tapes[a]),'K0 prefix');const used=new Set(core.tapes[a].flat()),extra=k.tapes[a].slice(8).flat();assert(extra.length===2*(dose-8)&&new Set(extra).size===extra.length&&extra.every(x=>!used.has(x)),'G disjoint extension');}}
let bad=W.key('R_8_2',core,core.read.length,632000102);bad=JSON.parse(JSON.stringify(bad));let x=bad.tapes[0].find(p=>bad.rail.includes(p[0])),y=bad.tapes[0].find(p=>!bad.rail.includes(p[0]));[x[0],y[0]]=[y[0],x[0]];let caught=false;try{validateRail(bad);}catch(e){caught=true;}assert(caught,'wrongrail undetected');receipt.mutations.push('wrong rail allocation rejected');
const specs=[];
for(const id of ['R_2_0','R_8_2','R_41_3','G_16','K0','LF4_TC6','QT_TC6_3']){const k=W.key(id,core,core.read.length,632000103);const seq=Array.from({length:80},(_,j)=>(j*j+7*j+3)%core.read.length);let z=M.codec(k,seq);specs.push({key:k,pt:[seq],S:[z.out],guards:z.guards,selected_guards:z.selected_guards});}
fs.writeFileSync(__dirname+'/generated/codec_specs.json',JSON.stringify(specs));
fs.writeFileSync(__dirname+'/MECHANICAL_CONTROLS.json',JSON.stringify(receipt,null,2)+'\n');
