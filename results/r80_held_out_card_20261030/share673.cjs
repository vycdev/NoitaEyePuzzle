'use strict';
// Rebuild each actual base source/key and both resulting keys from the trial.
const fs=require('fs'),readline=require('readline'),crypto=require('crypto');
const W=require('./worker673.cjs');
const [packetFile,outputFile]=process.argv.slice(2);const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
(async()=>{const stream=readline.createInterface({input:fs.createReadStream(packetFile),crlfDelay:Infinity});let pending=null,records=[],n=0;
 for await(const line of stream){const p=JSON.parse(line);if(!pending){pending=p;continue;}const a=pending,b=p;pending=null;
  if(a.trial!==b.trial||a.id!=='R_8_0'||b.id!=='K0')throw Error('roles');
  const {base,core}=W.base(a.trial,a.stage);
  if(!W.same(a.pt,base.pt)||!W.same(b.pt,base.pt)||!W.same(a.book,base.book)||!W.same(b.book,base.book))throw Error('source');
  for(const q of [a,b])if(!W.same(q.key,W.key(q.id,core,base.key.read.length,q.trial)))throw Error('key');
  if(!W.same(a.key.deck,core.deck)||!W.same(b.key.deck,core.deck))throw Error('deck');
  records.push({trial:a.trial,source_hash:hash(base.pt),base_key_hash:hash(base.key),core_hash:hash(core),book:base.book,language:a.language});n++;
 }
 if(pending)throw Error('incomplete pair');fs.writeFileSync(outputFile,JSON.stringify({blocks:n,records})+'\n');
})().catch(e=>{console.error(e);process.exit(1)});
