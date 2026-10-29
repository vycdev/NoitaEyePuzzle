'use strict';
const fs=require('fs'),crypto=require('crypto'),cp=require('child_process'),path=require('path');
const O=__dirname,sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const source=fs.readFileSync(O+'/verify.cjs','utf8'),text=source.slice(source.indexOf('function rng('),source.indexOf('\nconst ids='));
const rng=eval('('+text.trim()+')');let cases=[];
for(let i=0;i<20;i++){const id=104000000+i,stage='verify',stream='plain',n=[27,30,83][i%3],seed=BigInt('0x'+sha(JSON.stringify([104000000,stage,id,stream])).slice(0,16)),r=rng(stage,id,stream),actual=Array.from({length:128},()=>r.below(n)),gold=cp.execFileSync(O+'/generated/rng_check',[seed.toString(),String(n)],{encoding:'utf8'}).trim().split(',').map(Number);if(JSON.stringify(actual)!==JSON.stringify(gold))throw Error('MT19937_64 mismatch');cases.push({stage,id,n,draws:128,exact:true});}
fs.writeFileSync(O+'/RNG_CHECK.json',JSON.stringify({pass:true,implementation:'actual verify.cjs generator versus independent C++ std::mt19937_64; same SHA256 first64-bit seed, modulus output',cases,draws:2560},null,2)+'\n',{flag:'wx'});console.log('MT19937_64:2560/2560draws match');
