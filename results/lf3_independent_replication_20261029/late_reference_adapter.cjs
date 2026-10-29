'use strict';
// Post-seal comparison only; never used by frozen generator or scorer.
const fs=require('fs'),ref=require('./late_reference_encoder.cjs');
const groups=JSON.parse(fs.readFileSync(0,'utf8'));let bodies=0,chars=0,guard=0,errors=[];
for(const group of groups){const row=group.find(x=>x.arm==='LF3');const key={...row.key,id:'LF3',H:2,coeff:[1,1]};const eng=ref.engine(key);let g=0;
 for(let i=0;i<row.pt.length;i++){let x=eng.codec(row.pt[i]);bodies++;chars+=x.out.length;g+=x.guards;if(JSON.stringify(x.out)!==JSON.stringify(row.S[i]))errors.push({trial:row.trial,body:i});}
 guard+=g;if(g!==row.guard)errors.push({trial:row.trial,guard_expected:row.guard,guard_reference:g});
}
process.stdout.write(JSON.stringify({groups:groups.length,bodies,characters:chars,guard_activations:guard,discrepancies:errors,scope:'post-seal diagnostic; no changes to frozen output or decision'})+'\n');
