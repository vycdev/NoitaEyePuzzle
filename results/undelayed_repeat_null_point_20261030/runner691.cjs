'use strict';
const fs=require('fs'),F=require('./factory691.cjs');
function run(jobsFile,outputFile,deadline,mode='normal'){
 const jobs=JSON.parse(fs.readFileSync(jobsFile)),fd=fs.openSync(outputFile,'wx');let done=0,last=-1,parents={};
 const emit=p=>fs.writeSync(fd,JSON.stringify(p)+'\n');
 for(const q of jobs){
  if(Date.now()/1000>=+deadline)throw Error('deadline');
  if(q.trial!==last){parents={};last=q.trial;}
  if(!q.id.endsWith('_NULL')){
   const p=F.packet(q.id,q.trial,691000000,q.stage);parents[q.id]=p;emit(p);
  }else{
   const parent_id=q.id.slice(0,-5),p=parents[parent_id];if(!p)throw Error('null before parent');
   try{
    if(mode==='force-cap')throw Error('block-null rejection cap');
    if(mode==='force-error')throw Error('forced invariant error');
    let z=F.N.draw(p),H=F.C.detect(z.S).H;
    emit({...q,parent_id,control:true,status:'OK',S:z.S,H,null_receipt:z.null_receipt,source_hash:p.source_hash,book:p.book,language:p.language});
   }catch(e){
    if(e.message!=='block-null rejection cap')throw e;
    emit({...q,parent_id,control:true,status:'NULL_CAP',source_hash:p.source_hash,book:p.book,language:p.language,error:e.message});
   }
  }
  if(++done%256===0)process.stderr.write(JSON.stringify({done,total:jobs.length,utc:new Date().toISOString()})+'\n');
 }
 fs.closeSync(fd);
}
module.exports={run};if(require.main===module)run(...process.argv.slice(2));
