'use strict';
// Read-only historical synthetic-packet dose response. No plant generation.
const fs=require('fs'),path=require('path');
const ROOT=path.resolve(__dirname,'../..'),original=fs.readFileSync;
fs.readFileSync=function(p,...a){if(typeof p==='string'&&(/\/scratch\/|\/data\/derived\/messages\.json|return_anatomy_20261029|differential_rejoin_20261029|EYE_REPEAT_MAP|EYE_INPUT|\/MAPS\.json/.test(p)))throw Error('forbidden '+p);return original.call(this,p,...a);};
const D=require(ROOT+'/scripts/marathon8b_detector_20261029.cjs');
const [src,dst,deadline]=process.argv.slice(2),lines=fs.readFileSync(src,'utf8').trim().split('\n'),fd=fs.openSync(dst,'wx');
for(let i=0;i<lines.length;i++){
 if(Date.now()/1000>+deadline)throw Error('stage0 40min cap');
 const q=JSON.parse(lines[i]);q.H=D.detect(q.S).canonical;
 fs.writeSync(fd,JSON.stringify(q)+'\n');
 if((i+1)%64===0)process.stderr.write(JSON.stringify({done:i+1,total:lines.length})+'\n');
}
fs.closeSync(fd);
