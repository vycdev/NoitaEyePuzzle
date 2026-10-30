'use strict';
// New statistics; unchanged iteration58 detector and step82 physical codecs.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const ROOT=path.resolve(__dirname,'..');
const C=require('./card_redteam_20261029.cjs');
const sha=x=>crypto.createHash('sha256').update(JSON.stringify(x)).digest('hex');
function continuity(H){
 const pairs=[];
 for(const a of H)for(const b of H){
  if(a.i!==b.i||a.j!==b.j||b.start<a.end||b.other_start<a.other_end)continue;
  const gaps=[b.start-a.end,b.other_start-a.other_end];
  if(Math.max(...gaps)>8||Math.abs(b.offset-a.offset)>1)continue;
  const am=new Map(a.arrows),bm=new Map(b.arrows),shared=[...am.keys()].filter(x=>bm.has(x));
  if(!shared.length)continue;
  const agree=shared.filter(x=>am.get(x)===bm.get(x)).length;
  pairs.push({i:a.i,j:a.j,before:[a.start,a.end,a.other_start,a.other_end],after:[b.start,b.end,b.other_start,b.other_end],offsets:[a.offset,b.offset],gaps,shared:shared.length,agree,value:agree/shared.length});
 }
 const den=pairs.reduce((s,p)=>s+p.shared,0),num=pairs.reduce((s,p)=>s+p.agree,0);
 return {pairs,shared:den,agree:num,S1:den?num/den:null};
}
function rejoins(S){
 const rows=[];let total=0;
 for(let i=0;i<S.length;i++)for(let j=i+1;j<S.length;j++){
  const n=Math.min(S[i].length,S[j].length);let at=0;
  while(at<n&&S[i][at]===S[j][at])at++;
  if(!at||at===n)continue;
  let count=0;const end=Math.min(n,at+33);
  for(let t=at+1;t<end;t++)count+=S[i][t]===S[j][t];
  rows.push({i,j,divergence:at,start:at+1,end,count});total+=count;
 }
 return {S2:rows.length?total:null,rows};
}
function score(S,H){return {...continuity(H),...rejoins(S)};}
function packet(q){
 const W=require('./mixing_dial_confirmation_20261029.cjs');
 const P=require('./fingerprint_catalogue_20261029.cjs');
 const B=require('./repetition_structure_20261029.cjs');
 const K=require('./mixing_dial_flatness_20261029.cjs');
 const E=require('./marathon7_encoders_20261029.cjs');
 const p=q.arm==='no_copies'?{...P.source(q.trial,0),alphabet:B.load()[q.trial%9].alphabet}:W.totalEye(q.trial,.6);
 const key=q.law==='T_v2'?E.makeKey('T01',p.alphabet.length,q.key_trial):K.makeKey(q.law==='full'?'full':Number(q.law.slice(1)),p.alphabet.length,q.key_trial);
 const codec=q.law==='T_v2'?C.trackerCodec:C.deckCodec,S=p.pt.map(s=>codec(key,s));let chars=0;
 for(let i=0;i<S.length;i++){
  if(JSON.stringify(codec(key,S[i],true))!==JSON.stringify(p.pt[i]))throw Error('roundtrip');
  if(S[i].some((x,t)=>t&&x===S[i][t-1]))throw Error('adjacent double');chars+=S[i].length;
 }
 if(chars!==1027)throw Error('length');
 const H=C.detect({S}).H;
 return {...q,S,H,values:score(S,H),key_hash:sha(key),source_hash:sha(p.pt),book:p.book,language:q.trial%9<3?'en':'fi',roundtrip_characters:chars,doubles:0};
}
function oracles(){
 const h=(s,t,arrows)=>({i:0,j:1,start:s,end:s+27,other_start:t,other_end:t+27,offset:t-s,arrows});
 const a=Array.from({length:18},(_,x)=>[x,x+30]);
 const exact=continuity([h(0,0,a),h(28,28,a)]);if(exact.S1!==1)throw Error('exact relation');
 const shifted=continuity([h(0,0,a),h(28,29,a)]);if(shifted.S1!==1||shifted.pairs.length!==1)throw Error('one-letter shift');
 const excluded=continuity([h(0,0,a),h(28,30,a)]);if(excluded.S1!==null)throw Error('offset2');
 const gap=continuity([h(0,0,a),h(36,36,a)]);if(gap.S1!==null)throw Error('gap9');
 const R=require('./related_text_models_20261025.cjs'),r=R.A.rng(202610290830);
 let matches=0;for(let k=0;k<256;k++){
  const p=R.shuffle(R.ids(83),r),v=continuity([h(0,0,a),h(28,28,a.map(([x])=>[x,p[x]]))]);matches+=v.agree;
 }
 const mean=matches/(256*18);if(Math.abs(mean-1/83)>.01)throw Error('chance oracle');
 const z=rejoins([[0,1,2,3,4,5,6],[0,1,9,3,4,8,6]]);if(z.S2!==3)throw Error('identity returns');
 return {exact_relation:exact.S1,one_letter_shift:shifted.S1,offset2_excluded:true,gap9_excluded:true,random_relation:{permutations:256,arrows:4608,matches,mean,expectation:1/83},identity_returns:z.S2,no_pairs:excluded.S1};
}
function main(){
 const [mode,src,dst,deadline]=process.argv.slice(2);
 if(mode==='oracles'){fs.writeFileSync(dst,JSON.stringify(oracles(),null,2)+'\n',{flag:'wx'});return;}
 if(mode==='eye'){
  // Only reachable after the controller verifies both pilot gates. One read;
  // score only selected statistic plus its requested per-pair descriptions.
  const q=JSON.parse(fs.readFileSync(src));if(q.pass!==true)throw Error('pilot gate');
  const raw=JSON.parse(fs.readFileSync(ROOT+'/data/derived/messages.json'));
  const R=require('./related_text_models_20261025.cjs'),S=R.NAMES.map(n=>raw.messages[n].values.slice(1)),H=C.detect({S}).H;
  const selected=q.stat==='S1'?continuity(H):rejoins(S);
  const bc=H.filter(h=>h.i===7&&h.j===8&&((h.start===33&&h.other_start===32&&h.length===33)||(h.start===67&&h.other_start===65&&h.length===33)));
  const ew=rejoins(S.slice(0,2));
  fs.writeFileSync(dst,JSON.stringify({selected:q.stat,value:selected[q.stat],detail:selected,BC:continuity(bc),E1W1:ew.rows,Eye_reads:1,statistic_scope:'One selected packet statistic; BC arrow fraction and E1/W1 identity return count are predeclared descriptive components.'},null,2)+'\n',{flag:'wx'});return;
 }
 if(mode!=='batch')throw Error('mode');
 const jobs=JSON.parse(fs.readFileSync(src)),fd=fs.openSync(dst,'wx');
 for(let i=0;i<jobs.length;i++){
  if(Date.now()/1000>=+deadline)throw Error('deadline');
  fs.writeSync(fd,JSON.stringify(packet(jobs[i]))+'\n');
  if(i%32===0)process.stderr.write(JSON.stringify({done:i,total:jobs.length})+'\n');
 }
 fs.closeSync(fd);
}
module.exports={continuity,rejoins,score,oracles};if(require.main===module)main();
