'use strict';
// Post-screen instrument-only export through the same canonical detector and 304 null.
const fs=require('fs'),path=require('path');const root=path.resolve(__dirname,'../..'),D=require(root+'/scripts/marathon8b_detector_20261029.cjs'),N=require('../marathon20_mergeable_decks_20261029/block_null.cjs');
const input=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse),fd=fs.openSync(process.argv[3],'wx');
for(const q of input){q.H=D.detect(q.S).canonical;q.language='instrument';q.control=false;fs.writeSync(fd,JSON.stringify(q)+'\n');const v=N.draw(q);fs.writeSync(fd,JSON.stringify({id:q.id+'_NULL',parent_id:q.id,trial:q.trial,control:true,S:v.S,H:D.detect(v.S).canonical,null_receipt:v.null_receipt,language:'instrument'})+'\n')}fs.closeSync(fd);
