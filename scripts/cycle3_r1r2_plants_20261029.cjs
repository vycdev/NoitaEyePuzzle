'use strict';
// Exact read allowlist; inherited modules cannot open Eye/map/private inputs.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),DATA=process.env.NOITA_DATA_ROOT||'/Users/vycdev/code/NoitaEyePuzzle',OUT=ROOT+'/results/cycle3_r1r2_ladder_20261029';
const orig=fs.readFileSync,reads=new Set(),historical=ROOT+'/results/fingerprint_catalogue_20261029/PROTOCOL.json';
const books=JSON.parse(orig(historical,'utf8')).source.books;
const allowed=new Set([historical,OUT+'/PROTOCOL.json',ROOT+'/results/selection_matched_families_20261028/PROTOCOL.json',...books.map(b=>path.join(DATA,b.path))]);
fs.readFileSync=function(p,...args){p=path.resolve(String(p));if(!allowed.has(p)&&!(p.startsWith(ROOT+'/scripts/')&&p.endsWith('.cjs')))throw Error('Disallowed input '+p);reads.add(p);return orig.call(this,p,...args);};
const E=require('./repeat_map_redteam_synthetic_20261029.cjs'),P=require('./fingerprint_catalogue_20261029.cjs'),B=require('./repetition_structure_20261029.cjs'),F=require('./family_discrimination_20261027.cjs'),R=require('./related_text_models_20261025.cjs');
const sha=x=>crypto.createHash('sha256').update(x).digest('hex'),write=(p,x)=>fs.writeFileSync(p,JSON.stringify(x)+'\n',{flag:'wx'});
function canonicalRead(key){const coord=[],start=key.deck.indexOf(0);let p=start;for(let i=0;i<83;i++){coord[p]=i;p=key.S[p];}return key.read.map(p=>coord[p]);}
function main(){
 const proto=JSON.parse(fs.readFileSync(OUT+'/PROTOCOL.json','utf8')),stage=process.argv[2];R.assert(stage==='pilot','Only pilot generation is currently executable');
 const rows=[];
 for(const spec of proto.cases.pilot){
  const p=E.eyeVariant(spec.trial);R.assert(p.status==='ok','unpackable');R.assert(p.book.id===spec.book,'wrong book');
  const key=P.makeKey(B.cells[spec.mi],p.alphabet.length,spec.trial+3000000),ct=p.pt.map(t=>F.encode(key,t));ct.forEach((c,i)=>R.eq(F.decode(key,c),p.pt[i]));
  const answer={...spec,A:p.alphabet.length,alphabet:p.alphabet,book:p.book,key,plaintext:p.pt,ciphertext:ct};write(OUT+'/generated/evaluator/'+spec.id+'.json',answer);
  const known=p.pt.slice(0,3).concat([p.pt[3].slice(0,83)], [Array(ct[4].length).fill(-1)]),ciphertext=ct.slice(0,3).concat([ct[3].slice(0,83)],[ct[4]]);
  R.eq(known.slice(0,4).flat().length,400);
  const packet={id:spec.id,A:p.alphabet.length,read:canonicalRead(key),known,ciphertext};write(OUT+'/generated/inputs/'+spec.id+'_400.json',packet);
  rows.push({...spec,A:p.alphabet.length,known_characters:400,heldout_characters:136,body_lengths:ct.map(c=>c.length),full_replay_characters:ct.flat().length,roundtrip:true,answer_sha256:sha(JSON.stringify(answer)+'\n'),packet_sha256:sha(JSON.stringify(packet)+'\n')});
 }
 write(OUT+'/PILOT_PLANTS.json',{rows,reads:[...reads].sort(),guarded:true});console.log(JSON.stringify({stage,plants:rows.length,roundtrips:true}));
}
if(require.main===module)main();
