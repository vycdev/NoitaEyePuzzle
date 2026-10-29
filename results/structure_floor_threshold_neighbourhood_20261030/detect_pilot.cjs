'use strict';
const fs=require('fs'),crypto=require('crypto'),path=require('path');
const root=path.resolve(__dirname,'../..');
const pins={'scripts/marathon8b_detector_20261029.cjs':'1fea672fb215dec38e7c9a64ef6888e5bd05c1059eba9d19ce8efa1c3d53cdaa','scripts/related_text_models_20261025.cjs':'b7be800538cbc8202ef88093f07d496fdddfb436f39efb8611c37b8fbe9a00c2','scripts/anomaly_scan_20261025.cjs':'d992bcc5efa89f0e097cd454013139ae276010ac91b07b68129a4aa9fecced2e'};
const allowed=new Set(Object.keys(pins).map(p=>path.join(root,p)));
for(const [p,h] of Object.entries(pins))if(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,p))).digest('hex')!==h)throw Error('pin '+p);
const read=fs.readFileSync;fs.readFileSync=function(p,...args){if(typeof p==='string'&&path.isAbsolute(p)&&!allowed.has(p))throw Error('forbidden read '+p);return read.call(this,p,...args)};
const D=require(path.join(root,'scripts/marathon8b_detector_20261029.cjs'));
const data=JSON.parse(read.call(fs,0,'utf8'));process.stdout.write(JSON.stringify(data.map(S=>D.detect(S).canonical)));
