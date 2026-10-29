'use strict';
// Post-seal independent label->position replay, opposite representation from Python.
const fs=require('fs'),path=require('path'),assert=require('assert');
const dir=__dirname,load=p=>JSON.parse(fs.readFileSync(path.join(dir,p),'utf8'));
assert(fs.existsSync(path.join(dir,'N11_RESULT.json')),'all pilot outputs must be sealed first');
function inverse(U){const V=[];U.forEach((v,i)=>V[v]=i);return V;}
function verify(key,pt,ct){
 const n=key.deck.length,inv=key.actions.map(inverse);let chars=0;
 for(let i=0;i<pt.length;i++){
  let positions=inverse(key.deck);
  for(let t=0;t<pt[i].length;t++){
   const a=pt[i][t],c=ct[i][t],where=positions[c];
   assert.equal(where,key.read[a]);
   assert.equal(key.read.indexOf(where),a);
   assert.equal(positions.findIndex(x=>x===key.read[a]),c);
   positions=positions.map(site=>inv[a][site]);chars++;
  }
 }return chars;
}
let characters=0,packets=0;
for(const packet of load('generated/full_count_packets.json')){characters+=verify(packet.key,packet.pt,packet.S);packets++;}
const answers=load('generated/N11_answers.json');
for(const item of load('N11_INPUT_SEALS.json').manifest){
 const p=load(item.input),z=load(item.input.replace('_input.json','_output.json'));
 if(item.kind==='plant'){characters+=verify(answers[item.id].key,answers[item.id].plaintext,p.ciphertext);packets++;}
 if(z.key){characters+=verify(z.key,z.plaintext,p.ciphertext);packets++;}
 if(z.second_witness){characters+=verify(z.second_witness.key,z.second_witness.plaintext,p.ciphertext);packets++;}
}
const output={verdict:'PASS',implementation:'JavaScript inverse actions; label-to-position states; independent forward output and decode',packets,characters};
fs.writeFileSync(path.join(dir,'INDEPENDENT_REPLAY.json'),JSON.stringify(output,null,2)+'\n');console.log(JSON.stringify(output));
