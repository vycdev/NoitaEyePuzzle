'use strict';
// Post-seal factory replay, not the step271 worker or driver.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const task=__dirname,old=path.resolve(task,'../marathon18_late_resync_20261029');
const T=require(path.join(old,'source.cjs')),E=require(path.join(old,'encoders.cjs'));
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
for(const trial of [271020006,271020000]){
 const base=T.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'screen'});
 for(const id of ['TB3','RA12','RP16','FA16','SR12']){
  const key=E.key(id,base.key,trial),eng=E.engine(key),S=[],guards=[];
  for(const p of base.pt){const r=eng.codec(p);S.push(r.out);guards.push(r.guards);}
  process.stdout.write(JSON.stringify({trial,id,pt:base.pt,key,S,guards,source_hash:sha(base.pt),base_key_hash:sha(base.key),key_hash:sha(key),language:base.language,book:base.book})+'\n');
 }
}
