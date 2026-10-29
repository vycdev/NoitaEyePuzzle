'use strict';
// Exact historical encoders and the step-68 source; synthetic-only read boundary.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),OUT=ROOT+'/results/known_plaintext_ladder_20261029';
const originalRead=fs.readFileSync,reads=new Set();
const historical=ROOT+'/results/fingerprint_catalogue_20261029/PROTOCOL.json';
const sourceSpec=JSON.parse(originalRead(historical,'utf8')).source.books;
const allowed=new Set([historical,OUT+'/PROTOCOL.json',ROOT+'/results/selection_matched_families_20261028/PROTOCOL.json',...sourceSpec.map(b=>ROOT+'/'+b.path)]);
fs.readFileSync=function(file,...args){
 const p=path.resolve(String(file));
 if(!(allowed.has(p)||(p.startsWith(ROOT+'/scripts/')&&p.endsWith('.cjs'))))throw Error('Input outside synthetic allowlist: '+p);
 reads.add(p);return originalRead.call(this,file,...args);
};
const E=require('./repeat_map_redteam_synthetic_20261029.cjs');
const B=require('./repetition_structure_20261029.cjs');
const P=require('./fingerprint_catalogue_20261029.cjs');
const F=require('./family_discrimination_20261027.cjs');
const R=require('./related_text_models_20261025.cjs');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
function write(p,x){fs.writeFileSync(p,JSON.stringify(x)+'\n',{flag:'wx'});}
function main(){
 const protocol=JSON.parse(fs.readFileSync(OUT+'/PROTOCOL.json','utf8')),manifest=[];
 for(const spec of protocol.pilot_cases){
  const p=E.eyeVariant(spec.trial);R.assert(p.status==='ok','source packing failure');
  const key=P.makeKey(B.cells[spec.mi],p.alphabet.length,spec.trial+3000000);
  const pt=p.pt.slice(0,2),ct=pt.map(s=>F.encode(key,s));
  ct.forEach((s,i)=>R.eq(F.decode(key,s),pt[i]));
  R.eq(pt.map(s=>s.length),[98,102]);R.eq(R.lcp(pt[0],pt[1]),24);
  R.assert(ct.every(s=>s.every((x,t)=>!t||x!==s[t-1])),'adjacent double');
  const input={id:spec.id,family:spec.family,A:p.alphabet.length,alphabet:p.alphabet,known:pt,ciphertext:ct};
  const answer={...input,key,book:p.book,source_trial:spec.trial};
  write(OUT+'/generated/inputs/'+spec.id+'.json',input);
  write(OUT+'/generated/evaluator/'+spec.id+'.json',answer);
  manifest.push({...spec,book:p.book,characters:pt.flat().length,body_lengths:pt.map(s=>s.length),
   input_sha256:sha(JSON.stringify(input)+'\n'),answer_sha256:sha(JSON.stringify(answer)+'\n'),roundtrip:true});
 }
 write(OUT+'/PLANTS.json',{cases:manifest,source:'Unchanged E.eyeVariant; first two bodies only for tiny pilot.',reads:[...reads].map(p=>path.relative(ROOT,p)).sort(),forbidden_guard:true});
 console.log(JSON.stringify({plants:manifest.length,characters:manifest.reduce((s,x)=>s+x.characters,0),all_roundtrips:true}));
}
if(require.main===module)main();
