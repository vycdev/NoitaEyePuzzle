'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),OUT=ROOT+'/results/cycle3_propagation_solver_20261029';
const orig=fs.readFileSync,reads=new Set();
const historical=ROOT+'/results/fingerprint_catalogue_20261029/PROTOCOL.json';
const books=JSON.parse(orig(historical,'utf8')).source.books;
const allowed=new Set([historical,OUT+'/PROTOCOL.json',ROOT+'/results/selection_matched_families_20261028/PROTOCOL.json',...books.map(b=>ROOT+'/'+b.path)]);
fs.readFileSync=function(p,...args){p=path.resolve(String(p));if(!allowed.has(p)&&!(p.startsWith(ROOT+'/scripts/')&&p.endsWith('.cjs')))throw Error('Disallowed input '+p);reads.add(p);return orig.call(this,p,...args);};
const E=require('./repeat_map_redteam_synthetic_20261029.cjs'),P=require('./fingerprint_catalogue_20261029.cjs'),B=require('./repetition_structure_20261029.cjs'),F=require('./family_discrimination_20261027.cjs'),R=require('./related_text_models_20261025.cjs');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
const write=(p,x)=>fs.writeFileSync(p,JSON.stringify(x)+'\n',{flag:'wx'});
function main(){
 const protocol=JSON.parse(fs.readFileSync(OUT+'/PROTOCOL.json','utf8')),stage=process.argv[2],rows=[];
 for(const spec of protocol.cases[stage]){
  const p=E.eyeVariant(spec.trial);R.assert(p.status==='ok','Unpackable fresh plant');R.assert(p.book.id===spec.book,'wrong source book');
  const key=P.makeKey(B.cells[spec.mi],p.alphabet.length,spec.trial+3000000),ct=p.pt.map(s=>F.encode(key,s));
  ct.forEach((s,i)=>R.eq(F.decode(key,s),p.pt[i]));
  R.eq(p.pt.map(s=>s.length),R.LENGTHS);R.assert(ct.every(s=>s.every((c,t)=>!t||s[t-1]!==c)),'double');
  const answer={...spec,A:p.alphabet.length,alphabet:p.alphabet,book:p.book,key,plaintext:p.pt,ciphertext:ct};
  write(OUT+'/generated/evaluator/'+spec.id+'.json',answer);
  if(stage==='pilot'){
   const packet={id:spec.id,A:answer.A,known:p.pt.slice(0,2).concat([Array(ct[2].length).fill(-1)]),ciphertext:ct.slice(0,3)};
   write(OUT+'/generated/inputs/'+spec.id+'.json',packet);
   // Wrong packets are different passages of the same named public book; no answer is supplied to the solver.
   for(let w=0;w<2;w++){
    const q=E.eyeVariant(spec.wrong_trials[w]);R.assert(q.book.id===spec.book,'wrong control book');
    write(OUT+'/generated/inputs/'+spec.id+'_wrong'+w+'.json',{...packet,id:spec.id+'_wrong'+w,known:q.pt.slice(0,2).concat([Array(ct[2].length).fill(-1)])});
   }
  }
  rows.push({...spec,A:answer.A,body_lengths:ct.map(s=>s.length),characters:ct.flat().length,roundtrip:true,answer_sha256:sha(JSON.stringify(answer)+'\n')});
 }
 write(OUT+'/'+stage.toUpperCase()+'_PLANTS.json',{rows,reads:[...reads].map(p=>path.relative(ROOT,p)).sort(),guarded:true});
 console.log(JSON.stringify({stage,plants:rows.length,roundtrips:true}));
}
if(require.main===module)main();
