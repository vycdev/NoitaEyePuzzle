'use strict';
const fs=require('fs'),E=require('../marathon20_mergeable_decks_20261029/encoders.cjs'),fixtures=JSON.parse(fs.readFileSync(__dirname+'/generated/replication_fixtures.json'));
let chars=0;
for(const q of fixtures){const k=E.key('CG8',q.key,q.trial),e=E.engine(k);for(let i=0;i<q.pt.length;i++){const c=e.codec(q.pt[i]).out;if(JSON.stringify(c)!==JSON.stringify(q.S[i]))throw Error('CG8 production replication');if(JSON.stringify(e.codec(c,true).out)!==JSON.stringify(q.pt[i]))throw Error('CG8 decoder replication');chars+=c.length;}}
fs.writeFileSync(__dirname+'/CG8_PRODUCTION_REPLICATION.json',JSON.stringify({status:'PASS',packets:fixtures.length,characters:chars,unchanged317_encoder:true},null,2)+'\n');
