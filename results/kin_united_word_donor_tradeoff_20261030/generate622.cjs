'use strict';
const fs=require('fs'),L=require('./legacy622.cjs'),U=require('./united622.cjs'),W=require('./projection622.cjs');
const P=__dirname,layout=JSON.parse(fs.readFileSync(P+'/LAYOUT.json')).entries,index=JSON.parse(fs.readFileSync(P+'/generated/word_indices.json'));
function packetCore(q){
 const t=q.trial,base=L.SOURCE.editedSource({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386}),b=L.BOOKS.load()[t%9],r=L.rng('indep:'+t),starts=[];
 const indep=base.pt.map(p=>{const f=L.fragment(b,p.length-25,r);starts.push(f.at);return p.slice(0,25).concat(f.tokens);}),kn=L.kin(indep,b,t,2),arms={};
 for(const which of ['E','S']){
  const p=U.plan(kn.pt,layout,which,t);
  if(p.status==='FEASIBLE'){
   arms['T-'+which]={status:'ok',...L.passages(kn.pt,b,t,which,layout,p.attempts),planning:{attempts:p.attempts,rejected:p.rejected}};
   arms['U-C-'+which]=W.project(kn.pt,b,t,which,p,'CHAR',index[String(b.book)]);
   arms['U-W-'+which]=W.project(kn.pt,b,t,which,p,'WORD',index[String(b.book)]);
  }else for(const prefix of ['T-','U-C-','U-W-'])arms[prefix+which]={status:p.status,certificate:p.certificate,planning:{attempts:p.attempts,rejected:p.rejected}};
 }
 const keys=Object.fromEntries(q.families.map(f=>[f,L.key(t,base.alphabet.length,f==='K0'?'K0':'TC6')]));const out=[];
 for(const [arm,p]of Object.entries(arms))for(const family of q.families){
  const common={...q,arm,family,language:t%9<3?'en':'fi',book:base.book,kin_reference:kn.pt};if(!p.pt){out.push({...common,...p});continue;}
  L.intended(p.pt,2);const key=keys[family],S=L.encode(p.pt,key);out.push({...common,...p,key,S,H:L.D.detect(S).canonical,source_hash:L.sha(p.pt),key_hash:L.sha(key),source_rejections:base.rejections,source_attempts:base.structural_attempts,source_edits:base.edits,kin_edits:kn.edits});
 }
 return out;
}
function packet(q){try{return packetCore(q);}catch(e){if(!/ cap$/.test(e.message))throw e;const b=L.BOOKS.load()[q.trial%9];return ['T-E','U-C-E','U-W-E','T-S','U-C-S','U-W-S'].flatMap(arm=>q.families.map(family=>({...q,arm,family,status:'UNKNOWN',reason:'source_factory_cap',error:e.message,language:q.trial%9<3?'en':'fi',book:{id:b.book}})));}}
module.exports={packet};
if(require.main===module){const [jobsfile,outfile]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(jobsfile)),fd=fs.openSync(outfile,'wx');for(const q of jobs){if(Date.now()>Date.parse('2026-10-30T12:03:57Z'))throw Error('research deadline');for(const p of packet(q))fs.writeSync(fd,JSON.stringify(p)+'\n');process.stderr.write(JSON.stringify({trial:q.trial,done:true})+'\n');}fs.closeSync(fd);}
