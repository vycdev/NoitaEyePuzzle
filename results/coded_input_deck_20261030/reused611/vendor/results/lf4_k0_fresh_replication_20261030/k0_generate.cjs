'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.join(__dirname,'generated/factory'), dir=root+'/results/k0_source_s2_matched_ladder_20261030';
const SOURCE=require(dir+'/source.cjs'),TC=require(dir+'/tc109.cjs'),E=require(dir+'/encoders.cjs'),BASE=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs'),D=require(root+'/scripts/marathon8b_detector_20261029.cjs');
const hash=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
const jobs=JSON.parse(fs.readFileSync(process.argv[2]));const fd=fs.openSync(process.argv[3],'wx');
for(const q of jobs){
 const trial=q.trial,base=SOURCE.editedSource({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386});
 const k16=TC.makeKey({m:16,level:3,trial,c:.015673386},base.alphabet.length),key=E.key('K0',BASE.key('RA12',k16,trial),trial);
 const S=base.pt.map(p=>E.codec(key,p).out);
 const z={trial,cohort:q.cohort,language:trial%9<3?'en':'fi',book:base.book,pt:base.pt,key,S,H:D.detect(S).canonical,source_hash:hash(base.pt),key_hash:hash(key)};
 fs.writeSync(fd,JSON.stringify(z)+'\n');
}
fs.closeSync(fd);
