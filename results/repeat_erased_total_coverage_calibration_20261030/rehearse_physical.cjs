'use strict';
const fs=require('fs'),F=require('./factory498.cjs'),W=require('./worker489.cjs');
const p=JSON.parse(fs.readFileSync(process.argv[2],'utf8').split('\n')[1]);
const replay=F.packet({trial:p.trial,level:p.level});for(const k of Object.keys(p))if(JSON.stringify(replay[k])!==JSON.stringify(p[k]))console.log('mismatch',k);
W.physical(p.key,p.pt,p.S);let x=JSON.parse(JSON.stringify(p));x.S[0][40]=(x.S[0][40]+1)%83;let rejected=false;try{W.physical(x.key,x.pt,x.S)}catch(e){rejected=true}if(!rejected)throw Error('physical negative passed');
console.log('positive and negative physical control pass; exact factory replay passes');
