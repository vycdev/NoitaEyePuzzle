'use strict';
const fs=require('fs'),K=require('./generated/vendor/results/marathon26_return_timing_20261030/keys437.cjs'),E=require('./generated/vendor/results/marathon26_return_timing_20261030/canonical419.cjs');
const sources=fs.readFileSync(process.argv[2],'utf8').trim().split('\n').map(JSON.parse), rows=[],selectors=[];
for(const s of sources) for(const id of ['WF00','WF11','SF11']){
 const k=K.make(id,s.alphabet.length,s.trial),ct=s.pt.map(m=>{const x=E.codec(k,m);if(x.guards)throw Error('guard');const z=E.codec(k,x.out,true);if(JSON.stringify(z.out)!==JSON.stringify(m))throw Error('decode');return x.out;});
 const sel={id,trial:s.trial,language:s.book.language,pt:s.pt,alpha:k.params.alpha,beta:k.params.beta,choices:k.choices,book:s.book,edits:s.edits,source_attempts:s.structural_attempts};selectors.push(sel);
 rows.push({...sel,deck:k.deck,read:k.read,T:k.actions.map(p=>p.map(x=>(x+82)%83)),actions:k.actions,ct});
}
fs.writeFileSync(process.argv[3],JSON.stringify(selectors)+'\n');fs.writeFileSync(process.argv[4],JSON.stringify(rows)+'\n');
