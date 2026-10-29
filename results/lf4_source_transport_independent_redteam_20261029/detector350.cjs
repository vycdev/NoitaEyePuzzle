'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const here=__dirname,root=path.resolve(here,'../..');const original=fs.readFileSync.bind(fs);
const pins=JSON.parse(original(path.join(here,'INPUTS.json'),'utf8')).paths;
const allowed=new Set(pins.map(x=>path.resolve(x.path)).concat([path.join(here,'INPUTS.json'),__filename]));
fs.readFileSync=function(p,...rest){if(typeof p==='string'&&!allowed.has(path.resolve(p))&&!path.resolve(p).startsWith('/usr/')&&!path.resolve(p).startsWith('/System/')&&!path.resolve(p).startsWith('/opt/homebrew/'))throw Error('read not allowlisted '+p);return original(p,...rest)};
const d=pins.find(p=>p.path===path.join(root,'scripts/marathon8b_detector_20261029.cjs'));let b=fs.readFileSync(d.path);if(b.length!==d.bytes||crypto.createHash('sha256').update(b).digest('hex')!==d.sha256)throw Error('detector pin');
const D=require(d.path);const data=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(data.map(S=>D.detect(S).canonical)));
