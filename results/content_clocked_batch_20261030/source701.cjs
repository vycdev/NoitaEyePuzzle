'use strict';
const fs=require('fs'),crypto=require('crypto'),W=require('./reference701.cjs'),G=require('./geometry701.cjs');
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx'),arms=['UP_SUM24','DOWN_SUM24','UP_SUM2','DOWN_SUM2'];
for(const q of jobs){const {base:b}=W.base(q.trial,q.stage);const A=Object.fromEntries(arms.map(a=>[a,G.measure(b.pt,b.key.read.length,a)]));fs.writeSync(fd,JSON.stringify({trial:q.trial,language:q.trial%9<3?'en':'fi',book:b.book,source_hash:crypto.createHash('sha256').update(JSON.stringify(b.pt)).digest('hex'),A})+'\n');}fs.closeSync(fd);
