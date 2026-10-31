process.stderr.write('776_LOW_SERVER_ENTRY\n');
process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
'use strict';
const fs=require('fs'),path=require('path'),readline=require('readline'),F=require(path.resolve(__dirname,'../flat_arm_redteam_20261030/factory751.cjs'));
let last=null;
(async()=>{for await(const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){let q=JSON.parse(line),kt=751000000000+q.trial*10000+q.candidate,k;if(q.accepted){if(!last||last.kt!==kt)throw Error('accepted candidate mismatch');k={...last.k,id:'K0_LOW',accepted_key_trial:kt,draws:q.candidate+1,predicted_total:F.predict(last.k,q.language).total};}else{k=F.build('K0_LOW',q.A,kt);last={kt,k};}process.stdout.write(JSON.stringify(k)+'\n');let c=process.cpuUsage();if(process.env.CPU776_PATH)fs.writeFileSync(process.env.CPU776_PATH,String((c.user+c.system)/1e6));}})();
