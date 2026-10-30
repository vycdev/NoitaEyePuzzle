'use strict';
const fs=require('fs'),path=require('path'),root=path.resolve(__dirname,'../..');
const T=require('./source.cjs'), E=require('./encoders.cjs'), B=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs'), D=require(root+'/scripts/marathon8b_detector_20261029.cjs');
const jobs=JSON.parse(fs.readFileSync(process.argv[2])),fd=fs.openSync(process.argv[3],'wx');
for(const q of jobs){const t=q.trial,base=T.packet({id:'TB3',trial:t,source_trial:t,key_trial:t,m:16,level:3,c:.015673386,stage:'main'}),key=E.key('TC6',B.key('RA12',base.key,t),t),S=base.pt.map(p=>E.codec(key,p).out);fs.writeSync(fd,JSON.stringify({trial:t,language:base.language,book:base.book,S,H:D.detect(S).canonical})+'\n');}
fs.closeSync(fd);
