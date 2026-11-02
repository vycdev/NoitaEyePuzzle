'use strict';
const readline=require('readline'),K=require('../source_returns_20261102/keys_law875.cjs');
readline.createInterface({input:process.stdin,crlfDelay:Infinity}).on('line',s=>{const q=JSON.parse(s);if(q.kind!=='key')throw Error('key only');const b=K.TC.makeKey({m:16,level:3,c:.015673386,trial:q.trial},q.A);process.stdout.write(JSON.stringify(K.build(b,q.trial,'K0P'))+'\n');});
