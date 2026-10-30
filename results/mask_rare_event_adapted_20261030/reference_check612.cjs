'use strict';
const fs=require('fs'),M=require('./reference/machines582.cjs'),E=require('./reference/encoders570.cjs');
const jobs=JSON.parse(fs.readFileSync(process.argv[2]));let out={};
for(const j of jobs){
 const k=j.key,z=M.codec(k,j.seq);
 if(JSON.stringify(z.out)!==JSON.stringify(j.expected))throw Error('copied machine mismatch '+k.id);
 if(JSON.stringify(M.codec(k,z.out,true).out)!==JSON.stringify(j.seq))throw Error('copied decode');
 if(z.out.some((x,i)=>i&&x===z.out[i-1]))throw Error('double');
 if(k.kind!=='QT'){
   const e={...k,id:k.kind==='K0'?'K0':'TC6',H:k.kind==='LF4'?3:0};
   if(JSON.stringify(E.codec(e,j.seq).out)!==JSON.stringify(z.out))throw Error('570 mismatch');
 }
 out[k.id]={steps:j.seq.length,machines582:true,encoders570:k.kind!=='QT',doubles:0};
}
process.stdout.write(JSON.stringify(out)+'\n');
