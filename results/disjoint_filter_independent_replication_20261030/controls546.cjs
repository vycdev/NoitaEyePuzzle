'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const F=require('./graph546.cjs'),D=require('./detector.cjs'),M=require('./machines523.cjs');
const assert=(x,m)=>{if(!x)throw Error(m);},sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function fixtureKey(sizes){let off=0;const voices=sizes.map(n=>{const g={n,offset:off,mul:F.ids(n).map(a=>F.ids(n).map(b=>(a+b)%n)),inv:F.ids(n).map(a=>(n-a)%n),readers:[0]};off+=n;return g;});assert(off===83,'N');return {id:'FIXTURE',A:sizes.length,N:83,voices,route:F.ids(sizes.length),read:sizes.map(()=>0),steps:sizes.map(()=>sizes.map(()=>1)),D:F.ids(83),initial:sizes.map(()=>0)};}
function controls(){
 const result={};
 const S=[F.ids(36).map(i=>i%2),F.ids(36).map(i=>2+i%2)],H=D.detect(S).H,z=F.graph(H);
 assert(H.length===25&&z.a===4&&z.b===4&&z.unique_edges===4,'hand packet exact K2,2');
 result.hand_packet={S,H_hash:sha(H),expected:'K2,2 on0,1 and2,3; other79 isolated',graph:z};
 const h=[{arrows:[[0,1],[1,2],[4,5],[9,9]]},{arrows:[[1,0],[2,3],[5,6],[9,9]]}],hz=F.graph(h);
 assert(hz.a===4&&hz.b===2&&hz.multi_edges===2,'support distinct passages/reversal/loops');result.support_oracle=hz;
 const k=fixtureKey([41,42]),pt=[Array(126).fill(0),Array(126).fill(0)];k.route=[1,0];
 const starts=[[0,0],[0,1]],s=pt.map((p,i)=>M.codec(k,p,false,starts[i]).out),hs=D.detect(s).H,a=F.anatomy(k,pt,s,hs,starts);
 assert(hs.length>0&&a.a===42&&a.c===0&&a.accidental_edges===0&&a.guaranteed_edges>0,'guaranteed block largest42');
 result.all_guaranteed={passages:hs.length,graph:a,packet_hash:sha({k,pt,s,starts})};
 const crossk=fixtureKey([24,24,35]),cp=[Array(72).fill(0),Array(72).fill(1)],cs=cp.map(p=>M.codec(crossk,p).out),ch=D.detect(cs).H,cz=F.anatomy(crossk,cp,cs,ch);
 assert(ch.length>0&&cz.c===576&&cz.a===48&&cz.guaranteed_edges===0&&cz.accidental_edges===cz.cross_block_arrow_occurrences,'cross block accidental K24,24');
 result.cross_block_accidental={graph:cz,packet_hash:sha({crossk,cp,cs})};
 // Every edge has exactly one class; exhaustive small label relabellings preserve statistics.
 const perm=F.ids(83).map(x=>(7*x+3)%83),rel=H.map(h=>({...h,arrows:h.arrows.map(([x,y])=>[perm[x],perm[y]])}));
 assert(F.same(F.graph(rel),z),'label invariance');
 result.label_relabelling=true;result.status='PASS';
 return result;
}
if(require.main===module){const out=process.argv[2],z=controls();fs.mkdirSync(path.dirname(out),{recursive:true});fs.writeFileSync(out,JSON.stringify(z)+'\n',{flag:'wx'});console.log(JSON.stringify({status:z.status,hand:[z.hand_packet.graph.a,z.hand_packet.graph.b],guaranteed_a:z.all_guaranteed.graph.a,cross_c:z.cross_block_accidental.graph.c}));}
module.exports={controls};
