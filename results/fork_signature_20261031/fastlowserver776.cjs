process.stderr.write('776_FAST_LOW_SERVER_ENTRY\n');
process.on('uncaughtException',e=>{process.stderr.write(e.stack+'\n');process.exit(1)});
'use strict';
const fs=require('fs'),path=require('path'),readline=require('readline'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'../..'),OLD=ROOT+'/results/sticky_class_dose_20261030',V=OLD+'/generated/closure/vendor',R=require(V+'/scripts/related_text_models_20261025.cjs'),Core=require(V+'/results/marathon31_delayed_commit_20261030/core.cjs'),F=require(ROOT+'/results/flat_arm_redteam_20261030/factory751.cjs');
const ids=n=>Array.from({length:n},(_,i)=>i),shuffle=R.shuffle;
function screen(A,kt){
 // Only read is used from mixing_dial.makeKey. It is sampled before every discarded cycle/action draw, on a separate RNG from109.
 const rb=R.A.rng(202610290543+400000000+kt*109),read=R.sample(ids(83),A,rb);
 const s=crypto.createHash('sha256').update(JSON.stringify([109000000,'key',16,3,kt])).digest().readUInt32LE(0),r=R.A.rng(s);
 const regionF=read.concat(shuffle(ids(83).filter(x=>!read.includes(x)),r).slice(0,41-A)),fset=new Set(regionF),regionN=ids(83).filter(x=>!fset.has(x));
 // These consume109's RNG before S and therefore cannot be dropped.
 shuffle(ids(83),r).slice(0,41);shuffle(regionF,r);shuffle(regionN,r);
 const S=ids(83),sf=shuffle(regionF,r),sn=shuffle(regionN,r);regionF.forEach((p,i)=>S[p]=sf[i]);regionN.forEach((p,i)=>S[p]=sn[i]);const xf=shuffle(regionF,r),xn=shuffle(regionN,r);for(let i=0;i<41;i++)if(r.below(1e9)/1e9<.015673386)[S[xf[i]],S[xn[i]]]=[S[xn[i]],S[xf[i]]];
 //109's sixteen-swap actions and mixing_dial's actions are overwritten by RA12; their separate-stream draws affect no field used by the LOW test.
 const k=Core.key('RA12',{read,S,regionF,regionN,deck:ids(83)},kt);return{read:k.read,actions:k.actions};
}
function fields(k){return{read:k.read,actions:k.actions};}
(async()=>{for await(const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){let q=JSON.parse(line),kt=751000000000+q.trial*10000+q.candidate,k;if(q.accepted){let z=F.build('K0_LOW',q.A,kt);k={...z,id:'K0_LOW',accepted_key_trial:kt,draws:q.candidate+1,predicted_total:F.predict(z,q.language).total};}else if(q.verify){let a=screen(q.A,kt),b=fields(F.build('K0_LOW',q.A,kt));if(JSON.stringify(a)!==JSON.stringify(b))throw Error('screen construction differs');k={verified:true,hash:crypto.createHash('sha256').update(JSON.stringify(a)).digest('hex')};}else{k=screen(q.A,kt);}process.stdout.write(JSON.stringify(k)+'\n');let c=process.cpuUsage();if(process.env.CPU776_PATH)fs.writeFileSync(process.env.CPU776_PATH,String((c.user+c.system)/1e6));}})();
