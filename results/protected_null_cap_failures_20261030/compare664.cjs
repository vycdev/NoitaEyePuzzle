'use strict';
const fs=require('fs'), crypto=require('crypto');
const prior=require('../dice24_corner_forward_replication_v2_20261030/block_null.cjs');
const E=require('../dice24_corner_forward_replication_v2_20261030/encoders.cjs');
const instrumented=require('./null664.cjs');
const original=E.rng;
function old(p){let calls=0,h=crypto.createHash('sha256');E.rng=(...args)=>{const r=original(...args);return {below(n){const v=r.below(n);calls++;h.update(n+':'+v+';');return v;}}};let out;try{out={result:prior.draw(p)}}catch(e){if(e.message!=='block-null rejection cap')throw e;out={error:e.message,receipt:e.receipt}}finally{E.rng=original}out.calls=calls;out.trajectory=h.digest('hex');return out;}
function fresh(p){try{let {instrument,...result}=instrumented.draw(p);return {result,...instrument}}catch(e){if(e.message!=='block-null rejection cap')throw e;return {error:e.message,receipt:e.receipt,...e.instrument}}}
const lines=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse);
const selected=lines.filter(p=>p.id==='DICE24' && [646100001,646100002,646100047].includes(p.trial));if(selected.length!==3)throw Error('missing original');
let results=[];for(const p of selected){let a=old(p),b=fresh(p);if(JSON.stringify(a.result)!==JSON.stringify(b.result)||JSON.stringify(a.receipt)!==JSON.stringify(b.receipt)||a.error!==b.error||a.calls!==b.calls||a.trajectory!==b.trajectory)throw Error('instrument mismatch '+p.trial);results.push({trial:p.trial,fail:!!a.error,calls:a.calls,trajectory:a.trajectory,seconds:b.seconds,bodyStats:b.bodyStats,receipt:a.receipt||a.result.null_receipt});}fs.writeFileSync(process.argv[3],JSON.stringify(results,null,2)+'\n');
