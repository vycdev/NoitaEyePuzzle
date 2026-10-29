'use strict';
// Shared pinned detector, applied only to task-owned synthetic packets.
const fs=require('fs'),readline=require('readline');
const D=require('/Users/vycdev/code/NoitaEyePuzzle/scripts/marathon8b_detector_20261029.cjs');
(async()=>{
 const input=readline.createInterface({input:fs.createReadStream(process.argv[2]),crlfDelay:Infinity});
 const out=fs.openSync(process.argv[3],'wx');let n=0;
 for await(const line of input){let p=JSON.parse(line);let h=D.detect(p.S).canonical;fs.writeSync(out,JSON.stringify({trial:p.trial,id:p.id,control:p.control,H:h})+'\n');if(++n%12===0)console.error(n);}
 fs.closeSync(out);
})();
