'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto'),ROOT=path.resolve(__dirname,'../..'),seen=new Set(),orig=fs.readFileSync;
const access=JSON.parse(orig.call(fs,path.join(__dirname,'ACCESS.json'))),allowed=new Set(access.files),own=__dirname+path.sep;
fs.readFileSync=function(p,...args){if(typeof p==='string'){const s=path.resolve(p);if(!s.startsWith(own)&&!allowed.has(s))throw Error('undeclared '+s);seen.add(s);}return orig.call(this,p,...args);};
const E=require('./encoders.cjs'),T=require('../marathon18_late_resync_20261029/source.cjs'),R=require(ROOT+'/scripts/related_text_models_20261025.cjs'),D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function build(base,q){const k=E.key(q.id,base.key,q.trial),eng=E.engine(k),S=[],trace=[],pair=[];
 for(let i=0;i<base.pt.length;i++){const p=base.pt[i],z=eng.codec(p,false,i<2);R.eq(eng.codec(z.out,true).out,p);S.push(z.out);trace.push({guards:z.guards});if(i<2)pair.push(z.states);}
 R.eq(S.map(s=>s.length),R.LENGTHS);R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 const delta_trace=[];for(const t of [0,24,25,28,29,32,33,36,37,39,40,49]){
  const a=t?pair[0][t-1]:{D:k.deck,h:[],last:-1},b=t?pair[1][t-1]:{D:k.deck,h:[],last:-1};
  delta_trace.push({after_inputs:t,support:a.D.filter((x,j)=>x!==b.D[j]).length,history_aligned:JSON.stringify(a.h)===JSON.stringify(b.h),last_aligned:a.last===b.last,input_disagreements:base.pt[0].slice(0,t).filter((x,j)=>x!==base.pt[1][j]).length});
 }
 const rr=E.rng('four-unequal-support',q.trial),four_unequal_support=[];
 for(let j=0;j<64;j++){let L=k.deck.slice(),V=k.deck.slice();for(let t=0;t<4;t++){const a=rr.below(k.read.length);let b=rr.below(k.read.length-1);if(b>=a)b++;L=k.actions[a].map(p=>L[p]);V=k.actions[b].map(p=>V[p]);}const s=L.filter((v,i)=>v!==V[i]).length;if(q.id==='LF4TC1'&&s>16)throw Error('support bound');four_unequal_support.push(s);}
 return {...q,S,pt:base.pt,key:k,H:D.detect(S).canonical,source_hash:sha(base.pt),key_hash:sha(k),base_key_hash:sha(base.key),language:base.language,book:base.book,trace,delta_trace,four_unequal_support,edits:base.edits,structural_attempts:base.structural_attempts};
}
const [src,dst,deadline]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');let previous=null,base=null;
for(let i=0;i<jobs.length;i++){if(Date.now()/1000>=+deadline)throw Error('deadline');const q=jobs[i];
 if(previous!==q.trial){base=T.packet({id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage});previous=q.trial;}
 const z=build(base,q);if(q.id==='TB3')R.eq(z.S,base.S);fs.writeSync(fd,JSON.stringify(z)+'\n');
 if(q.make_null){const n=require('./block_null.cjs').draw(z),S=n.S;R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);fs.writeSync(fd,JSON.stringify({...q,id:q.id+'_NULL',parent_id:q.id,control:true,S,H:D.detect(S).canonical,language:z.language,book:z.book,source_hash:z.source_hash,null_receipt:n.null_receipt})+'\n');}
 if((i+1)%16===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
}fs.closeSync(fd);fs.writeFileSync(dst+'.IO.json',JSON.stringify([...seen].sort(),null,2)+'\n');
