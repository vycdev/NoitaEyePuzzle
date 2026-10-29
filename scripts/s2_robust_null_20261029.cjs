'use strict';
// Step88 imports every historical source/codec/statistic unchanged.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..'),seen=new Set(),originalRead=fs.readFileSync;
fs.readFileSync=function(p,...args){if(typeof p==='string'){
 const s=path.resolve(p);
 if(s.includes('/scratch/'))throw Error('forbidden scratch read');
 if(process.argv[2]!=='eye'&&(s.endsWith('/data/derived/messages.json')||s.includes('EYE_REPEAT_MAP')||s.includes('EYE_INPUT')||s.endsWith('/MAPS.json')))throw Error('forbidden target read');
 seen.add(s);
}return originalRead.call(this,p,...args);};
const Q=require('./post_divergence_returns_20261029.cjs');
const R=require('./related_text_models_20261025.cjs'),C=require('./card_redteam_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function source(trial,arm){
 // At zero substitution rate this exact imported adapter retains the same
 // natural base at every position, changing only the required fork letters.
 const p=arm==='E'?Q.substitutionSource(trial,0):Q.source(trial,arm);
 R.eq(p.pt.map(s=>s.length),R.LENGTHS);
 R.eq(p.pt.flatMap((s,i)=>p.pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 if(arm==='E'){
  // Independently audit that differences can occur only at mandatory forks.
  const pair=R.ids(9).map(()=>Array(9).fill(0));let k=0;
  for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)pair[i][j]=pair[j][i]=R.PREFIX[k++];
  for(let t=0;t<Math.max(...R.LENGTHS);t++){
   const allowed=new Set();
   for(let i=0;i<9;i++){
    const parent=R.ids(9).filter(j=>j===i||pair[i][j]>=t);
    if(parent.some(j=>j!==i&&pair[i][j]===t))parent.forEach(j=>allowed.add(j));
   }
   const untouched=R.ids(9).filter(i=>t<p.pt[i].length&&!allowed.has(i));
   if(untouched.length)for(const j of untouched)R.eq(p.pt[j][t],p.pt[untouched[0]][t]);
  }
 }
 return p;
}
function measure(S){
 const z=Q.score(S,['S2']);let count25=0,opportunities25=0;const historical_rows=[];
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const n=Math.min(S[i].length,S[j].length);let d=0;while(d<n&&S[i][d]===S[j][d])d++;
  if(d===n)continue;const end=Math.min(n,d+25);let count=0;
  for(let t=d;t<end;t++)count+=S[i][t]===S[j][t];
  historical_rows.push({i,j,divergence:d,start:d,end,count});count25+=count;opportunities25+=end-d;
 }
 const rows=z.rows,kept=rows.filter(p=>p.i!==0||p.j!==1);
 return {S2:z.S2,drop_E1W1:kept.length?kept.reduce((s,p)=>s+p.count,0):null,
  historical25:count25,opportunities25,rows,historical_rows,
  opportunities32:rows.reduce((s,p)=>s+p.end-p.start,0),
  drop_opportunities32:kept.reduce((s,p)=>s+p.end-p.start,0)};
}
function packet(q){
 const p=source(q.trial,q.arm);
 const K=require('./mixing_dial_flatness_20261029.cjs'),E=require('./marathon7_encoders_20261029.cjs');
 const key=q.law==='T_v2'?E.makeKey('T01',p.alphabet.length,q.key_trial):K.makeKey(q.law==='full'?'full':Number(q.law.slice(1)),p.alphabet.length,q.key_trial);
 const codec=q.law==='T_v2'?C.trackerCodec:C.deckCodec,S=p.pt.map(s=>codec(key,s));
 for(let i=0;i<9;i++){
  R.eq(codec(key,S[i],true),p.pt[i]);R.assert(S[i].every((x,t)=>!t||x!==S[i][t-1]),'adjacent double');
 }
 R.eq(S.flatMap((s,i)=>S.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 return {...q,S,values:measure(S),key_hash:sha(key),source_hash:sha(p.pt),book:p.book,
  language:q.trial%9<3?'en':'fi',roundtrip_characters:1027,doubles:0,armE_audited:q.arm==='E'};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='oracles'){
  const hand=Q.oracles(),replays=[];
  for(const arm of 'ABCD'){
   const old=fs.readFileSync(ROOT+'/results/post_divergence_returns_20261029/generated/B_'+arm+'_packets.jsonl','utf8').trim().split('\n').map(JSON.parse);
   for(const law of ['m8','m16','full','m32']){
    const q=old.find(p=>p.law===law),z=packet({law,trial:q.trial,key_trial:q.key_trial,arm,stage:'historical_replay'});
    R.eq(z.S,q.S);R.eq(z.source_hash,q.source_hash);R.eq(z.key_hash,q.key_hash);R.eq(z.values.S2,q.values.S2);
    replays.push({arm,law,trial:q.trial,S2:z.values.S2,ciphertext_exact:true,source_exact:true,key_exact:true});
   }
  }
  fs.writeFileSync(dst,JSON.stringify({verdict:'PASS',step86_hand_oracles:hand,step86_PilotB_seed_replays:replays},null,2)+'\n',{flag:'wx'});return;
 }
 if(mode==='eye'){
  const gate=JSON.parse(fs.readFileSync(src));R.assert(gate.pass_gate===true,'Stage1 binding gate');
  const raw=JSON.parse(fs.readFileSync(ROOT+'/data/derived/messages.json'));
  const S=R.NAMES.map(n=>raw.messages[n].values.slice(1)),values=measure(S);
  // Freeze the reconciliation result before any rank is calculated.
  fs.writeFileSync(dst,JSON.stringify({S,values,names:R.NAMES,Eye_reads:1,
   reconciliation_pass:values.historical25===56&&values.opportunities25===900})+'\n',{flag:'wx'});return;
 }
 R.assert(mode==='batch','mode');const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  R.assert(Date.now()/1000<+deadline,'stage deadline');fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');
  if((i+1)%32===0)process.stderr.write(JSON.stringify({done:i+1,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);
 fs.writeFileSync(dst+'.IO.json',JSON.stringify({files:[...seen].map(x=>path.relative(ROOT,x)),packets:jobs.length},null,2)+'\n');
}
module.exports={source,measure,packet};if(require.main===module)main();
