'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const m=JSON.parse(fs.readFileSync(path.join(__dirname,'INPUTS.json'))),allow=new Map(m.paths.map(x=>[x.path,x]));
for(const [p,x] of allow){let b=fs.readFileSync(p);if(b.length!==x.bytes||crypto.createHash('sha256').update(b).digest('hex')!==x.sha256)throw Error('pin '+p);}
const orig=fs.readFileSync;fs.readFileSync=function(p,...a){if(typeof p==='string'&&path.isAbsolute(p)&&!allow.has(path.resolve(p)))throw Error('unlisted read '+p);return orig.call(this,p,...a);};
const root='/Users/vycdev/code/NoitaEyePuzzle',F=require(root+'/results/marathon18_late_resync_20261029/source.cjs'),E=require(root+'/results/lf_family_joint_card_20261029/encoders.cjs');
const trial=+process.argv[2],p=F.packet({id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'336'});
process.stdout.write(JSON.stringify({pt:p.pt,key:E.key('K0',p.key,trial),book:p.book,edits:p.edits,rejected_plans:p.rejected_plans,rejections:p.rejections,attempts:p.structural_attempts,baseline_events:p.baseline_events})+'\n');
