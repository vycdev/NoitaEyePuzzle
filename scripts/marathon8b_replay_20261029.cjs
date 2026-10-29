'use strict';
// Saved-packet replay, no fresh trials and no target adapter.
const fs=require('fs'),W=require('./marathon8b_sampler_20261029.cjs'),E=require('./marathon8b_encoders_20261029.cjs');
const H=require('./idea_marathon_6_20261029.cjs'),P=require('./fingerprint_catalogue_20261029.cjs'),Q=require('./marathon8b_worker_20261029.cjs'),R=require('./related_text_models_20261025.cjs');
const OUT='results/marathon8b_20261029',read=n=>fs.readFileSync(OUT+'/generated/'+n,'utf8').trim().split('\n').map(JSON.parse);
const saved=read('d_pilot_packets.jsonl'),examples=new Map();
for(const q of saved){const name=q.id+'_'+q.language;if(!examples.has(name))examples.set(name,q);}
let historical=0,u1=0,characters=0;
for(const q of examples.values()){
 const p=W.totalEye(q.trial,.6),A=p.alphabet.length;
 if(q.id==='D_U1'){
  const key=Q.contextU1Key(A,q.trial);
  p.pt.forEach((s,i)=>{R.eq(P.contextCodec(key,s),q.S[i]);R.eq(P.contextCodec(key,q.S[i],true),s);});u1++;
 }else{
  const key=H.key(q.id.slice(2),A,q.trial);
  p.pt.forEach((s,i)=>{R.eq(H.codec(key,s),q.S[i]);R.eq(H.codec(key,q.S[i],true),s);});historical++;
 }characters+=1027;
}
const bells=read('b_pilot_packets.jsonl').filter(q=>q.id==='B01').slice(0,2);let physical=0;
for(const q of bells){
 const p=W.totalEye(q.trial,.6),k=E.key('B01',p.alphabet.length,q.trial);
 for(let i=0;i<9;i++){
  let pos=Array.from({length:83},(_,x)=>k.deck.indexOf(x)),out=[];
  for(const a of p.pt[i]){
   out.push(pos.indexOf(k.read[a]));
   const inv=Array.from({length:83},(_,x)=>k.actions[a].indexOf(x));pos=pos.map(x=>inv[x]);
  }R.eq(out,q.S[i]);physical+=out.length;
 }
}
const original=fs.readFileSync('scripts/idea_marathon_6_20261029.cjs','utf8').replaceAll('idea_marathon_6_20261029','marathon8b_20261029');
R.eq(original,fs.readFileSync('scripts/marathon8b_context_20261029.cjs','utf8'));
const z={all_pass:true,saved_historical_M08_M09_M01_packets:historical,saved_U1_packets:u1,historical_codec_replayed_characters:characters,B01_card_position_replay_packets:bells.length,B01_card_position_replayed_characters:physical,whole_context_copy_matches_with_only_output_directory_renamed:true,new_plants:0};
fs.writeFileSync(OUT+'/MATCHED_CODEC_REPLAY.json',JSON.stringify(z,null,2)+'\n');console.log(JSON.stringify(z));
