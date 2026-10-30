'use strict';
const fs=require('fs'),W=require('./worker740.cjs'),F=require('./generated/closure/constructions599.cjs'),ids=F.ids,same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);let tests=[],chars=0;
for(const [N,A]of [[19,8],[23,9],[31,11],[83,27],[83,30]])for(const arm of ['IRREG_R6_3','IRREG_8_0','IRREG_6_1','IRREG_8_1'])for(let trial=740000200;trial<740000216;trial++){
 const k=W.key(arm,{deck:ids(N)},A,trial,N),B=new Set(k.read),want=arm.includes('_8_')?8:6;
 if(k.dose!==want)throw Error('strength');
 for(const U of [k.S,...k.actions])if(new Set(U).size!==N||k.read.some(x=>B.has(U[x])))throw Error('bank separation');
 for(const tape of k.tapes)if(tape.length!==want||new Set(tape.flat()).size!==2*want)throw Error('disjoint swaps');
 let r=W.rng('cert',N,A,trial),word=ids(256).map(()=>r.below(A)),z=W.codec(k,word);if(!same(W.codec(k,z.out,true).out,word)||z.out.some((x,i)=>i&&x===z.out[i-1]))throw Error('codec');chars+=word.length;
 let start1={D:ids(N),q:ids(k.d).map(()=>r.below(A)),h:[],last:-1},start2={D:F.shuffle(ids(N),r),q:ids(k.d).map(()=>r.below(A)),h:[],last:-1};
 let s1=W.codec(k,word.slice(0,k.d),false,start1).state,s2=W.codec(k,word.slice(0,k.d),false,start2).state;
 if(!same(s1.q,s2.q))throw Error('settle');let sigma=[];s1.D.forEach((x,i)=>sigma[x]=s2.D[i]);if(!same(W.codec(k,word.slice(k.d),false,s1).out.map(x=>sigma[x]),W.codec(k,word.slice(k.d),false,s2).out))throw Error('covariance');
 tests.push({N,A,arm,trial,dose:k.dose,settling:k.d,bank:k.read,legal:true});
}
const Module=require('module'), oracle=new Module(__dirname+'/oracle735.cjs',module);oracle.filename=__dirname+'/oracle735.cjs';oracle.paths=module.paths;oracle._compile(fs.readFileSync(__dirname+'/pinned735/worker735.cjs','utf8'),oracle.filename);
for(const A of [27,30])for(let t=740000700;t<740000708;t++){const c={deck:ids(83)},a=W.key('IRREG_R6_3',c,A,t),b=oracle.exports.key('IRREG_R6_3',c,A,t);if(!same(a,b))throw Error('735 primary key changed');let word=ids(200).map(x=>x%A);if(!same(W.codec(a,word),oracle.exports.codec(b,word)))throw Error('735 primary codec changed');}
// Source-free N83 K0 and R_6_3 constructor controls: authenticated TC/core keys.
const V=__dirname+'/generated/closure/vendor',TC=require(V+'/results/marathon31_delayed_commit_20261030/tc109.cjs'),Core=require(V+'/results/marathon31_delayed_commit_20261030/core.cjs');let audit=[];
for(const A of [27,30])for(let trial=740000300;trial<740000364;trial++){
 let b=TC.makeKey({m:16,level:3,c:.015673386,trial},A),core=Core.key('RA12',b,trial);
 for(const id of ['K0','R_6_3','IRREG_R6_3','IRREG_8_0','IRREG_6_1','IRREG_8_1']){let k=W.key(id,core,A,trial),r=W.rng('full-audit',trial),word=ids(256).map(()=>r.below(A)),o=W.codec(k,word).out;if(!same(W.codec(k,o,true).out,word)||o.some((v,i)=>i&&v===o[i-1]))throw Error('full audit');
 if(id==='K0')for(let a=0;a<A;a++)if(k.read.some(x=>k.actions[a][x]===k.read[a]))throw Error('K0 guard premise');audit.push({A,trial,id,accepted:1,arm_attempts:1,base_action_attempts:b.attempts,core_action_attempts:core.core_attempts});chars+=word.length;}
}
fs.writeFileSync(__dirname+'/LEGALITY.json',JSON.stringify({status:'PASS',tests,constructor_audit:audit,characters:chars,constructor_attempts:'128 accepted keys /128 attempts per arm; inherited base/core per-letter rejection attempts listed individually',primary_exact_oracle_cases:16,primary_law:'Identical735 algorithm and seed domains except required740 independent namespace and new trial IDs; unchanged735 files hash pinned',K0_SPARSE:{status:'NOT_BUILT',reason:'A new S can be made legal by constrained matching, but no proof within Stage1 establishes movement of the finite gap2-12 preferred-class return scale toward1/83 while changing only reader/S. A conjugation changes no scale. No unproved numerical surrogate is promoted to an arm.'}},null,2)+'\n');
