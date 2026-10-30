'use strict';
const fs=require('fs'),crypto=require('crypto'),P=__dirname,W=require('./worker747.cjs'),Old=require('../source_budget_dose_20261030/machine740.cjs'),V=P+'/generated/closure/vendor',O=V+'/results/marathon31_delayed_commit_20261030',TC=require(O+'/tc109.cjs'),Core=require(O+'/core.cjs');
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),records=[];
for(let z=0;z<16;z++){let A=z%2?30:27,t=747000500+z,raw=TC.makeKey({m:16,level:3,c:.015673386,trial:t},A),core=Core.key('RA12',raw,t);
 for(let m of ['K0','R_6_3','IRREG_R6_3']){let a=W.key(m,core,A,t),b=Old.key(m,core,A,t);if(!same(a,b))throw Error('key identity');let s=Array.from({length:136},(_,i)=>(i*7+z)%A);if(!same(W.codec(a,s),Old.codec(b,s)))throw Error('codec identity');records.push({t,A,m,identical:true});}
}
fs.writeFileSync(P+'/MACHINE_IDENTITY.json',JSON.stringify({status:'PASS',records,required_constructor_and_codec:'Exact objects against unchanged745 machine740',report_only_pins:['machines701.cjs','machines739.cjs'],R80:'632 branch preserved, finite external key comparison in R80_IDENTITY.json'}));
