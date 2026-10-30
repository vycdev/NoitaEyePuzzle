'use strict';
const fs=require('fs'),path=require('path');
const [src,dst]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),menu=JSON.parse(fs.readFileSync(__dirname+'/MENU.json'));
const M=require('./machines726.cjs'),C=require('./reused705/coded705.cjs');
const fd=fs.openSync(dst,'wx'),sha=C.sha;let last=-1,b,core,p5;
function split(p){
 const out={equal_digit_hits:0,different_digit_hits:0,equal_digit_opportunities:0,different_digit_opportunities:0,equal_digit_unmoved_hits:0,equal_digit_dynamic_reader_hits:0,different_digit_chance_hits:0,equal_digit_common_continuation_unmoved_hits:0,equal_digit_other_history_hits:0};
 const staticReader=p.key.kind==='K0'&&p.key.d===0;
 let traces=null;
 if(staticReader)traces=p.pt.map(seq=>{let D=p.key.deck.slice();return seq.map(a=>{const old=D;D=p.key.actions[a].map(x=>old[x]);return old;});});
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  const d=C.R.lcp(p.S[i],p.S[j]);
  for(let lag=1;lag<=4;lag++){
   const t=d+lag;if(t>=Math.min(p.S[i].length,p.S[j].length))continue;
   const same=p.pt[i][t]===p.pt[j][t],prefix=same?'equal_digit':'different_digit',hit=p.S[i][t]===p.S[j][t];
   out[prefix+'_opportunities']++;out[prefix+'_hits']+=hit;
   if(hit){
    if(!same)out.different_digit_chance_hits++;
    else if(staticReader){
     const site=p.key.read[p.pt[i][t]];
     if(traces[i][t][site]!==traces[j][t][site])throw Error('equal digit hit not relative-deck fixed site');
     out.equal_digit_unmoved_hits++;
     const common=p.pt[i].slice(d+1,t).every((a,u)=>a===p.pt[j][d+1+u]);
     if(common){let x=site;for(let u=t-1;u>d;u--)x=p.key.actions[p.pt[i][u]][x];if(p.key.actions[p.pt[i][d]][x]!==p.key.actions[p.pt[j][d]][x])throw Error('common continuation support theorem');out.equal_digit_common_continuation_unmoved_hits++;}
     else out.equal_digit_other_history_hits++;
    }else out.equal_digit_dynamic_reader_hits++;
   }
  }
 }
 return out;
}
for(const q of jobs){
 if(Date.now()/1000>q.deadline)throw Error('research deadline');
 if(q.trial!==last){({base:b,core}=C.B.base(q.trial,q.stage));p5=null;last=q.trial;}
 let p;
 if(q.id==='K0'||q.id==='R_6_3')p=C.B.packet(q,b,core);
 else{
  p5=p5||C.source('P5',q.trial,b);if(!p5.legal)throw Error('illegal P5 source');
  const spec=menu.spec[q.id],k=q.id==='P5_BASE'?C.codedKey(5,b,q.trial):M.key(spec.shape,spec.A,spec.m,{...b.key,read:b.key.read.slice(0,5)},q.trial);
  const S=p5.pt.map(s=>M.codec(k,s));for(let i=0;i<9;i++)if(!C.same(M.codec(k,S[i],true),p5.pt[i]))throw Error('physical roundtrip');
  if(!C.same(S.flatMap((s,i)=>S.slice(i+1).map(t=>C.R.lcp(s,t))),C.R.PREFIX))throw Error('opening geometry');
  p={...q,control:false,key:k,pt:p5.pt,S,H:C.B.canonical(S),book:b.book,language:p5.language,guards:0,selected_guards:0,output_class_F:k.output_class_F,code:p5.code,frames:p5.frames,source_receipt:p5.source_receipt,source_hash:sha(p5.pt),key_hash:sha(k),coverage:k.coverage||M.coverage(k)};
 }
 p.early_split=split(p);fs.writeSync(fd,JSON.stringify(p)+'\n');
 if(q.null){const n=C.Null.draw(p);fs.writeSync(fd,JSON.stringify({id:q.id+'_NULL',parent_id:q.id,trial:q.trial,stage:q.stage,control:true,S:n.S,H:C.B.canonical(n.S),null_receipt:n.null_receipt,output_class_F:p.output_class_F,book:p.book,language:p.language,guards:0,selected_guards:0})+'\n');}
}
fs.closeSync(fd);
