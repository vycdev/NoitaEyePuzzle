'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm'),crypto=require('crypto'),K=require('./engine_corrected.cjs'),E=require('../lf_family_joint_card_20261029/encoders.cjs');
const root=path.resolve(__dirname,'../..'),ids=n=>Array.from({length:n},(_,i)=>i),rng=K.rng,shuffle=K.shuffle;
const eq=(x,y)=>{if(JSON.stringify(x)!==JSON.stringify(y))throw Error('factory mismatch');};
const R={ids,shuffle,eq,assert:x=>{if(!x)throw Error('assert')},A:{rng}};
function extract(f,a,b){let t=fs.readFileSync(path.join(root,f),'utf8');return t.slice(t.indexOf(a),t.indexOf(b,t.indexOf(a)));}
const code=extract('results/marathon18_late_resync_20261029/tc109.cjs','function makeKey(','\nfunction codec('),rand=(...tags)=>K.tagged(109000000,...tags),base={makeKey:(m,A,t)=>({read:shuffle(ids(83),rng(202610290543+400000000+t*109)).slice(0,A)})};
let ctx={R,K:base,ids,rand,shuffle};vm.createContext(ctx);vm.runInContext(code+'\nthis.f=makeKey;',ctx);let n=0;
for(let t=0;t<16;t++){let trial=339010000+t,A=t%2?30:27,b=ctx.f({m:16,level:3,trial,c:.015673386},A),old=E.key('LF4',b,trial),ours=K.key(trial,A);for(const f of ['read','deck','actions'])eq(old[f],ours[f]);n++;}
fs.writeFileSync(path.join(__dirname,'FACTORY_COMPARISON.json'),JSON.stringify({cases:n,fields:['read','deck','actions'],mismatches:0,scope:'historical producer factory vs post-seal corrected factory; factory dependence shared, no claim of independent factory law'},null,2)+'\n');
