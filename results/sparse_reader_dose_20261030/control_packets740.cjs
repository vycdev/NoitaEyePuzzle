'use strict';
// Pure seeded uniform-letter fixtures. No public-book source function is called.
const fs=require('fs'),W=require('./worker740.cjs'),V=__dirname+'/generated/closure/vendor',O=V+'/results/marathon31_delayed_commit_20261030',TC=require(O+'/tc109.cjs'),Core=require(O+'/core.cjs'),D=require(O+'/detector.cjs'),Null=require(O+'/block_null.cjs'),L=[98,102,117,101,136,123,118,119,113],R=require(V+'/scripts/related_text_models_20261025.cjs');let out=[];
function uniformTrie(A,r){const pair=Array.from({length:9},()=>Array(9).fill(999));let at=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[at++];let pt=L.map(()=>[]);for(let t=0;t<Math.max(...L);t++){const active=L.map((n,i)=>i).filter(i=>t<L[i]),seen=new Set();for(const i of active)if(!seen.has(i)){const parent=active.filter(j=>pair[i][j]>=t);parent.forEach(j=>seen.add(j));const used=new Set(),names=[];for(const j of parent)if(!used.has(j)){const child=parent.filter(k=>pair[j][k]>t);child.forEach(k=>used.add(k));let a;do{a=r.below(A);}while(names.includes(a));names.push(a);child.forEach(k=>pt[k][t]=a);}}}return pt;}
for(let z=0;z<4;z++){
 const A=z%2?30:27,trial=740000800+z,r=W.rng('hand-uniform-control',trial),pt=uniformTrie(A,r),base=TC.makeKey({m:16,level:3,c:.015673386,trial},A),core=Core.key('RA12',base,trial);
 for(const id of ['K0','R_6_3','IRREG_R6_3','IRREG_8_0','IRREG_6_1','IRREG_8_1']){
  const k=W.key(id,core,A,trial),enc=pt.map(s=>W.codec(k,s)),S=enc.map(s=>s.out),p={trial,id,stage:'source_free_control',control:false,pt,S,H:D.detect(S).H,key:k,book:{id:'source-free'},language:A===27?'en':'fi',guards:enc.reduce((v,x)=>v+x.guards,0),selected_guards:enc.reduce((v,x)=>v+x.selected_guards,0),output_class_F:core.regionF.map(x=>core.deck[x])};out.push(p);const n=Null.draw(p);out.push({trial,id:id+'_NULL',parent_id:id,stage:p.stage,control:true,S:n.S,H:D.detect(n.S).H,null_receipt:n.null_receipt,book:p.book,language:p.language,guards:0,selected_guards:0,output_class_F:p.output_class_F});
 }
}
fs.writeFileSync(__dirname+'/generated/source_free_control_packets.jsonl',out.map(x=>JSON.stringify(x)).join('\n')+'\n');
