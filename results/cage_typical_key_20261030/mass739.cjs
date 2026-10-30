'use strict';
const fs=require('fs'),M=require('./machines739.cjs'),W=require('./reference739.cjs'),TC=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/tc109.cjs'),Core=require('./reused611/vendor/results/marathon31_delayed_commit_20261030/core.cjs');
const L=[98,102,117,101,136,123,118,119,113];
function run(ids,base,dst){let out=[];for(let id of ids){let keys=[];for(let i=0;i<64;i++){let A=i<32?27:30,t=base+i,r=M.rng('iid',t,A),k,prep;
 if(id.includes('_c')){k=M.key(id,A,t);prep=M.prepare(k);}else{let b=TC.makeKey({trial:t,m:16,level:3,c:.015673386},A),core=Core.key('RA12',b,t);k=W.key(id,core,A,t);}
 let O=0,V=0,replicas=[];for(let j=0;j<16;j++){let pt=L.map(n=>Array.from({length:n},()=>r.below(A))),S=pt.map(s=>id.includes('_c')?M.codec(k,s,false,null,prep).out:W.M.codec(k,s).out),g=M.gaps(S);O+=g.O;V+=g.V;replicas.push([g.O,g.V]);}
 let Omega=O/(O+V);if(!Number.isFinite(Omega))throw Error('undefined iid');keys.push({trial:t,A,O,V,Omega,below:Omega<.2,replicas});}
 let below=keys.filter(x=>x.below).length;out.push({id,n:64,below,MASS_GAP_KILL:below>=32,keys});process.stderr.write(JSON.stringify({id,below,kill:below>=32})+'\n');}
 fs.writeFileSync(dst,JSON.stringify(out,null,2)+'\n');return out;}
module.exports={run};if(require.main===module)run(JSON.parse(process.argv[2]),+process.argv[3],process.argv[4]);
