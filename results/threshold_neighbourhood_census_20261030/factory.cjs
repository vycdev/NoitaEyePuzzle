'use strict';
// Frozen inherited source/key factory adapter; never executes an old driver.
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const here=__dirname, manifest=JSON.parse(fs.readFileSync(path.join(here,'INPUTS.json')));
const allowed=new Map(manifest.paths.map(x=>[x.path,x]));
for(const [p,v] of allowed){const b=fs.readFileSync(p);if(b.length!==v.bytes||crypto.createHash('sha256').update(b).digest('hex')!==v.sha256)throw Error('pin '+p);}
const read=fs.readFileSync, actual=new Set();
process.on('exit',()=>process.stderr.write(JSON.stringify({reads:[...actual].sort()})+'\n'));
fs.readFileSync=function(p,...a){if(typeof p==='string')actual.add(path.resolve(p));if(typeof p==='string' && path.isAbsolute(p) && !allowed.has(path.resolve(p)))throw Error('unlisted read '+p); return read.call(this,p,...a);};
const root='/Users/vycdev/code/NoitaEyePuzzle';
const source=require(root+'/results/marathon18_late_resync_20261029/source.cjs');
const keys=require(root+'/results/marathon18_late_resync_20261029/encoders.cjs');
const trial=Number(process.argv[2]); if(!Number.isSafeInteger(trial)||trial<305000000)throw Error('bad trial');
const base=source.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'305'});
const k8=keys.key('RA12',base.key,trial);
const out={trial,language:trial%9<3?'en':'fi',book:base.book,pt:base.pt,key16:base.key,key8:k8,source_hash:base.source_hash};
process.stdout.write(JSON.stringify(out)+'\n');
