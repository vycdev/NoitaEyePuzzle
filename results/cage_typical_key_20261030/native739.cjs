'use strict';
const fs=require('fs'),M=require('./machines739.cjs');let fixtures=[],accepted=0,attempts=0,zero=[];
for(let c of[41,32])for(let law of M.LAWS)for(let A of[27,30])for(let i=0;i<8;i++){
 attempts++;let id=law+'_c'+c,k=M.key(id,A,739030000+c*10000+A*100+i),z=M.prepare(k);accepted++;
 if(new Set(k.deck).size!==83||new Set(k.letter_map).size!==A)throw Error('bijection');
 for(let p of[...k.T,...k.P,...k.pair.flat()])if(new Set(p).size!==83||p.slice(0,A).some(x=>x>=A))throw Error('cage');
 let w=Array.from({length:1027},(_,t)=>(t*t+7*t+i)%A),out=M.codec(k,w,false,null,z).out;
 if(out.some((x,t)=>t&&x===out[t-1])||JSON.stringify(M.codec(k,out,true,null,z).out)!==JSON.stringify(w))throw Error('codec');
 if(i===0)fixtures.push({id,trial:k.trial,key:k,pt:[w],S:[out],guards:0,selected_guards:0});
}
fs.writeFileSync(process.argv[2],JSON.stringify({attempts,accepted,fixtures},null,2)+'\n');console.log(JSON.stringify({attempts,accepted,physical_fixtures:fixtures.length}));
