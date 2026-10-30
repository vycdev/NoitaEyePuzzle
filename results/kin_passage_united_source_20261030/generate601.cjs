'use strict';
const fs=require('fs'),L=require('./legacy601.cjs'),U=require('./united601.cjs');
const P=__dirname,layout=JSON.parse(fs.readFileSync(P+'/LAYOUT.json')).entries;
function packet(q,archive=false){
 const t=q.trial,base=L.SOURCE.editedSource({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386}),b=L.BOOKS.load()[t%9],r=L.rng('indep:'+t),starts=[];
 const indep=base.pt.map(p=>{const f=L.fragment(b,p.length-25,r);starts.push(f.at);return p.slice(0,25).concat(f.tokens);}),kn=L.kin(indep,b,t,2);
 let arms;
 if(archive)arms={'KINP-E':L.passages(kn.pt,b,t,'E',layout),'KINP-S':L.passages(kn.pt,b,t,'S',layout)};
 else{
  arms={NAT:{status:'ok',pt:base.pt},KIN:{status:'ok',...kn}};
  for(const which of ['E','S']){
   const p=U.plan(kn.pt,layout,which,t);
   if(p.status==='FEASIBLE'){
    arms['KINP-'+which]={status:'ok',...L.passages(kn.pt,b,t,which,layout,p.attempts),planning:{attempts:p.attempts,rejected:p.rejected}};
    arms['KINP-U-'+which]=U.assign(kn.pt,b,t,which,p);
   }else{arms['KINP-U-'+which]={status:p.status,certificate:p.certificate,planning:{attempts:p.attempts,rejected:p.rejected}};arms['KINP-'+which]={status:'MISSING_MATCH',reason:'no_feasible_matched_layout'};}
  }
 }
 const out=[];
 for(const [arm,p]of Object.entries(arms)){
  if(!p.pt){out.push({...q,arm,...p,language:t%9<3?'en':'fi',book:base.book,kin_reference:kn.pt});continue;}
  if(arm!=='NAT')L.intended(p.pt,2);
  for(const family of q.families){const k=L.key(t,base.alphabet.length,family==='K0'?'K0':'TC6'),S=L.encode(p.pt,k);
   out.push({...q,...p,status:'ok',family,arm,language:t%9<3?'en':'fi',book:base.book,key:k,S,H:L.D.detect(S).canonical,source_hash:L.sha(p.pt),key_hash:L.sha(k),kin_reference:kn.pt,source_rejections:base.rejections,source_attempts:base.structural_attempts,source_edits:base.edits,kin_edits:kn.edits});
  }
 }
 return out;
}
function main(){const [mode,jobsfile,outfile]=process.argv.slice(2),jobs=JSON.parse(fs.readFileSync(jobsfile)),fd=fs.openSync(outfile,'wx');
 for(const q of jobs){if(Date.now()>Date.parse('2026-10-30T11:45:35Z'))throw Error('deadline');for(const p of packet(q,mode==='archive'))fs.writeSync(fd,JSON.stringify(p)+'\n');process.stderr.write(JSON.stringify({trial:q.trial,done:true})+'\n');}fs.closeSync(fd);
}
module.exports={packet};if(require.main===module)main();
