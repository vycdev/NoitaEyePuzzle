'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');const root=path.resolve(__dirname,'../..'),dir=path.join(root,'notes/pending'),ledger=path.join(root,'notes/IDEAS.md');let text=fs.readFileSync(ledger,'utf8'),folds=[];
for(const n of fs.readdirSync(dir).filter(n=>n.endsWith('_IDEAS_ROWS.md')).sort()){
 const p=path.join(dir,n),b=fs.readFileSync(p),hash=crypto.createHash('sha256').update(b).digest('hex'),marker='<!-- step758 administrative pending fold:'+n+' sha256:'+hash+' -->';
 if(!text.includes(marker)){
  let s=b.toString('utf8').replace(/\]\(([^\n)]+)\)/g,(all,u)=>{if(/^(?:[a-z]+:|#|\/)/i.test(u))return all;let pos=u.indexOf('#'),file=pos<0?u:u.slice(0,pos),anchor=pos<0?'':u.slice(pos);return ']('+path.relative(path.join(root,'notes'),path.resolve(dir,file)).split(path.sep).join('/')+anchor+')';});
  text+='\n\n'+marker+'\n\n'+s;folds.push({file:n,sha256:hash,bytes:b.length,link_destinations_rebased:true,administrative_only:true});
 }
 fs.unlinkSync(p);
}
fs.writeFileSync(ledger,text);fs.writeFileSync(path.join(__dirname,'DELIVERY_LEDGER_FOLD.json'),JSON.stringify({status:'PASS',folds,forbidden_study_notes_not_opened:true,pending_handoff_exception:'Only explicit housekeeping intake; bytes folded without consulting study753/757 notes or results.'},null,2)+'\n');console.log(JSON.stringify({folded:folds.map(x=>x.file)}));
