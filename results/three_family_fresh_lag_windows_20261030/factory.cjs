'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const here=__dirname,manifest=JSON.parse(fs.readFileSync(path.join(here,'INPUTS.json')));
const allowed=new Map(manifest.paths.map(x=>[x.path,x]));
for(const [p,v] of allowed){const b=fs.readFileSync(p);if(b.length!==v.bytes||crypto.createHash('sha256').update(b).digest('hex')!==v.sha256)throw Error('pin '+p);}
const source=require('./source.cjs'),TC=require('./tc109.cjs'),keys=require('./encoders.cjs');
const trial=Number(process.argv[2]);if(!Number.isSafeInteger(trial)||trial<375000000)throw Error('trial');
const q={id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386,stage:'305'};
const p=source.editedSource(q),key16=TC.makeKey(q,p.alphabet.length),key8=keys.key('RA12',key16,trial);
process.stdout.write(JSON.stringify({trial,language:trial%9<3?'en':'fi',book:p.book,pt:p.pt,key16,key8,source_hash:crypto.createHash('sha256').update(JSON.stringify(p.pt)).digest('hex'),edits:p.edits,rejected_plans:p.rejected_plans,structural_attempts:p.structural_attempts,rejections:p.rejections,baseline_events:p.baseline_events,baseline_source_hash:p.baseline_source_hash})+'\n');
