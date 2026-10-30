'use strict';
const fs=require('fs'),path=require('path'),D=__dirname,G=D+'/generated',C=G+'/closure',V=C+'/vendor';
const T=require(V+'/results/marathon31_delayed_commit_20261030/source.cjs'), TC=require(V+'/results/marathon31_delayed_commit_20261030/tc109.cjs'), Core=require(V+'/results/marathon31_delayed_commit_20261030/core.cjs'), K0=require(V+'/results/lf4_k0_fresh_replication_20261030/encoders.cjs'),N=require(V+'/results/marathon31_delayed_commit_20261030/block_null.cjs'),Detector=require(V+'/results/marathon31_delayed_commit_20261030/detector.cjs'), D2=require(V+'/scripts/marathon8b_detector_20261029.cjs'),M=require(C+'/machines599.cjs'),WF=require(C+'/wf/keys450.cjs'),E=require(C+'/wf/canonical419.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const jobs=JSON.parse(fs.readFileSync(process.argv[2])), fd=fs.openSync(process.argv[3],'wx'),end=Number(process.argv[4]);
for(const q of jobs){
 if(Date.now()/1000>=end)throw Error('deadline');
 const spec={id:'TB3',trial:q.trial,source_trial:q.trial,key_trial:q.trial,m:16,level:3,c:.015673386,stage:q.stage||'pilot'}, b=T.editedSource(spec);b.key=TC.makeKey({...spec,trial:q.trial},b.alphabet.length);const core=Core.key('RA12',b.key,q.trial);
 for(const id of ['WF11','K0']){
  let k,enc;
  if(id==='WF11'){k=WF.make('WF11',b.key.read.length,q.trial);enc=s=>E.codec(k,s);}
  else {let z=K0.key('K0',core,q.trial);k={...z,id:'K0',kind:'K0',tape:'K0',d:0,guard:true,spare:Array.from({length:83},(_,i)=>i).find(i=>!z.read.includes(i)),output_class_F:z.regionF.map(i=>z.deck[i])};enc=s=>M.codec(k,s);}
  const S=b.pt.map(s=>enc(s).out),H=Detector.detect(S).H;
  if(!same(H,D2.detect(S).canonical))throw Error('detector disagreement');
  const p={trial:q.trial,id,pt:b.pt,S,H,key:k,book:b.book,language:q.trial%9<3?'en':'fi',edits:b.edits,source_attempts:b.structural_attempts,source_rejections:b.rejections};
  fs.writeSync(fd,JSON.stringify(p)+'\n');
  if(q.null){try{let n=N.draw(p),Hn=Detector.detect(n.S).H;if(!same(Hn,D2.detect(n.S).canonical))throw Error('null detector disagreement');fs.writeSync(fd,JSON.stringify({trial:q.trial,id:id+'_NULL',S:n.S,H:Hn,receipt:n.null_receipt,book:b.book,language:p.language,status:'ok'})+'\n');}catch(e){if(!String(e).includes('block-null rejection cap'))throw e;fs.writeSync(fd,JSON.stringify({trial:q.trial,id:id+'_NULL',status:'CAP',book:b.book,language:p.language})+'\n');}}
 }
 process.stderr.write(q.trial+'\n');
}
fs.closeSync(fd);fs.writeFileSync(process.argv[3]+'.dependencies.json',JSON.stringify(Object.keys(require.cache).filter(p=>p.startsWith(C+'/')).map(p=>p.slice(C.length+1)).sort(),null,2)+'\n');
