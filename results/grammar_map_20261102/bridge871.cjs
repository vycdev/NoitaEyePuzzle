'use strict';
const readline=require('readline'),fs=require('fs'),crypto=require('crypto'),A=require('./anchors871.cjs'),K=require('./keys_law871.cjs');
const rl=readline.createInterface({input:process.stdin,crlfDelay:Infinity});
rl.on('line',s=>{const q=JSON.parse(s);let out;
 if(q.kind==='anchor')out=A.make(q.law,q.trial);
 else if(q.kind==='key'){const base=K.TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A);out=K.build(base,q.trial,'K0P');}
 else if(q.kind==='pins')out=Object.keys(require.cache).map(p=>({path:p,bytes:fs.statSync(p).size,sha256:crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex')}));
 else throw Error('request');
 process.stdout.write(JSON.stringify(out)+'\n');});
