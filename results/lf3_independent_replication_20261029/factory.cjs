'use strict';
// Synthetic source and base key only. No historical driver or measurements.
const path=require('path');
const root=path.resolve(__dirname,'../..');
const fs=require('fs'),crypto=require('crypto'),raw=fs.readFileSync;
const pins=JSON.parse(raw.call(fs,path.join(__dirname,'INPUT_PINS.json'))).files;
const allowed=new Map(pins.map(x=>[path.join(root,x.path),x]));
for(const [p,v] of allowed){const b=raw.call(fs,p);if(b.length!==v.bytes||crypto.createHash('sha256').update(b).digest('hex')!==v.sha256)throw Error('pin mismatch '+p);}
fs.readFileSync=function(p,...args){if(typeof p==='string'){let q=path.resolve(p);if(!q.startsWith(__dirname+path.sep)&&!allowed.has(q))throw Error('unlisted read '+q);}return raw.call(this,p,...args);};
process.env.NOITA_DATA_ROOT=root;
process.env.EDIT_NAMESPACE='271000000';
const source=require('./source_adapter.cjs');
const base=require('./source_key.cjs');
const core=require('./core8_key.cjs');
const trial=Number(process.argv[2]);
if (!Number.isSafeInteger(trial)||trial<334000000||trial>=335000000) throw Error('namespace');
const q={id:'TB3',trial,source_trial:trial,key_trial:trial,m:16,level:3,c:.015673386};
const p=source.editedSource(q);const k16=base.makeKey(q,p.alphabet.length);const k8=core.key('RA12',k16,trial);
process.stdout.write(JSON.stringify({trial,language:trial%9<3?'en':'fi',book:p.book,pt:p.pt,key8:k8,key16:k16,source_hash:p.baseline_source_hash})+'\n');
