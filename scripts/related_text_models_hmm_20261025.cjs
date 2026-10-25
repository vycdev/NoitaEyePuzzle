// Phase II: fresh masks for a mechanistic edit estimator, not an Eye-key fit.
'use strict';
const R=require('./related_text_models_20261025.cjs'),I=require('./related_text_models_inference_20261025.cjs'),fs=require('fs'),path=require('path');
const PAIRS=[[0,1],[0,2],[1,2],[6,7],[6,8],[7,8]],CP=[24,24,24,20,20,20],WIDTH=PAIRS.reduce((s,[i,j],k)=>s+Math.min(R.LENGTHS[i],R.LENGTHS[j])-CP[k],0);
function declare(){
 R.guard('phaseII declaration after failed forest, before fresh masks and new estimator test');
 R.put('PHASE2_PROTOCOL.json',{created_utc:new Date().toISOString(),reason:'The first forest gives roughly93% within-triple accuracy but has zero high-confidence edit recall. Its coarse feature bins lose short distances, and unrelated canonical alignments dominate the training loss. Preserve that failed estimator; do not tune and reuse its test split as fresh validation.',hypothesis:'For random full shared-class permutations, before a class-history change, equal inputs emit equal labels and differing inputs emit different labels; a same-class substitution preserves synchronization. After a class-history change equality is approximately1/83 until a rare compensating history. A two-state irreversible approximation can use future returns to locate a limited subset of edits. Its probability calibration must be tested on fresh literal known substitutions and challenged under indels/word edits.',ranks:[2,3,4],fresh_sets_per_rank:3072,splits:{training:[0,512],calibration:[512,1024],test:[1024,3072]},source:'Unchanged selected triples/char/.04 source and supplied-key class laws, wholly new seeds. No Eye masks or values affect edits.',seed_rule:'Source SEED+4000000000+rank*100003+trial*89; key SEED+4100000000+rank*100003+trial*97.',pairs:PAIRS,prefixes:CP,sites_per_set:WIDTH,fields:['ciphertext_equal','literal_same_index_plaintext_difference','literal_substitution_run_size'],truth:'These selected char cells preserve aligned character indices apart from observed terminal cropping. Literal position differences and contiguous difference-run sizes are known generator truth, without canonical edit ambiguities.',hmm:'States synchronized and divergent. Learn interior substitution probability and conditional same-class probability from training; first-fork input difference is certain. S+equal staysS, S+different movesS with q orD with1-q. D equality probability fixed1/83, absorbingD. Forward-backward gives conditional edit probabilities. This is an approximation to the sampled full-deck dynamics, not a theorem for every key.',confidence:'Calibration threshold .50,.55,...,.95,.98; at least100 interior selections, Wilson95 lower edit precision>=.80; choose lowest passing. Test reports literal edit precision/recall, event-size accuracy, packet-stratified bootstrap95 intervals, excludes mandatory first-fork from headline accuracy.',mask_diagnostic:'The same forward negative log likelihood on each complete mask (not independent-bit z scores); joint sum across six pairs. Calibrate against independent fresh sets. A low tail is an additional diagnostic, not a retroactive modification of the original frozen532-column metric. Also compute nearest-neighbor Hamming full-mask density using training masks and independent calibration/test.',stress:'All7 earlier edit laws,64 fresh sets each at each declared rate per rank; evaluate transfer to direct position differences, not invented indel types. Low transfer or mask misfit prevents unconditional content claims.',no_unknown_key_fit:true,original_key_gate_credit_or_change:0,source_sha256:R.sha(fs.readFileSync(__filename))});
 console.log(JSON.stringify({stage:'phase2 declare',sites:WIDTH}));
}
function generate(rankArg){
 const rank=+rankArg,selected=R.get('SELECTION.json').selected[rank-1],cell=R.cells()[selected.cell],N=3072,b=Buffer.alloc(N*WIDTH*3),qstats={same:0,different:0},checks=[];R.guard('phaseII wholly fresh known-edit masks rank'+rank);
 for(let t=0;t<N;t++){
  if(t%64===0)R.guard();let lang=t%2?'fi':'en',c=R.corpora()[lang],p=R.source(c,cell,R.A.rng(R.SEED+4000000000+rank*100003+t*89)),key=R.key(selected.family,c.alphabet.length,R.A.rng(R.SEED+4100000000+rank*100003+t*97),c),ct=p.plaintext.map(x=>R.encode(key,x)),z=0;
  for(let [pi,[i,j]] of PAIRS.entries()){
   let n=Math.min(ct[i].length,ct[j].length),truth=R.ids(n).map(a=>+(p.plaintext[i][a]!==p.plaintext[j][a])),sizes=new Uint8Array(n);
   for(let a=CP[pi];a<n;){let end=a+1;while(end<n&&truth[end]===truth[a])end++;if(truth[a])for(let v=a;v<end;v++)sizes[v]=Math.min(17,end-a);a=end;}
   for(let a=CP[pi];a<n;a++,z++){
    let at=(t*WIDTH+z)*3;b[at]=+(ct[i][a]===ct[j][a]);b[at+1]=truth[a];b[at+2]=sizes[a];
    if(t<512&&a>CP[pi]&&truth[a]){qstats.different++;qstats.same+=key.classes[p.plaintext[i][a]]===key.classes[p.plaintext[j][a]];}
   }
  }
  if(t<2)checks.push({trial:t,rank,source:p,key,ciphertext:ct});
 }
 const name='HMM_'+rank+'.u8';fs.writeFileSync(path.join(R.GEN,name),b,{flag:'wx'});R.put('generated/HMM_'+rank+'_CHECKS.json',checks);R.put('HMM_DATA_'+rank+'.json',{status:'COMPLETE',rank,sets:N,width:WIDTH,fields:3,q_training:qstats,bytes:b.length,sha256:R.sha(b),completed_utc:new Date().toISOString()});console.log(JSON.stringify(R.get('HMM_DATA_'+rank+'.json')));
}
function stress(rankArg){
 const rank=+rankArg,selected=R.get('SELECTION.json').selected[rank-1],menu=R.cells().filter(c=>c.genealogy==='triples'&&c.mode!=='none'),N=menu.length*64,b=Buffer.alloc(N*WIDTH*4);let reps=[],rep=0;R.guard('HMM alternative edit-law stress rank'+rank);
 for(let cell of menu)for(let t=0;t<64;t++,rep++){
  if(t%16===0)R.guard();let lang=t%2?'fi':'en',c=R.corpora()[lang],p=R.source(c,cell,R.A.rng(R.SEED+4400000000+rank*100003+rep*113)),key=R.key(selected.family,c.alphabet.length,R.A.rng(R.SEED+4500000000+rank*100003+rep*127),c),ct=p.plaintext.map(x=>R.encode(key,x)),z=0;
  for(let [pi,[i,j]] of PAIRS.entries()){
   let truth=I.alignment(p.plaintext[i],p.plaintext[j]);for(let at=CP[pi];at<Math.min(ct[i].length,ct[j].length);at++,z++){
    let base=(rep*WIDTH+z)*4;b[base]=+(ct[i][at]===ct[j][at]);b[base+1]=+(p.plaintext[i][at]!==p.plaintext[j][at]);b[base+2]=(truth.mapping[at]>=0&&truth.mapping[at]!==at)?6:truth.kind[at];b[base+3]=truth.size[at];
   }
  }
  reps.push({rep,mode:cell.mode,rate:cell.rate,lang});
 }
 fs.writeFileSync(path.join(R.GEN,'HMM_STRESS_'+rank+'.u8'),b,{flag:'wx'});R.put('HMM_STRESS_'+rank+'.json',{status:'COMPLETE',rank,sets:N,width:WIDTH,fields:4,replicates:reps,bytes:b.length,sha256:R.sha(b),completed_utc:new Date().toISOString()});console.log(JSON.stringify({rank,sets:N,stage:'HMM stress complete'}));
}
if(require.main===module){let [stage,...args]=process.argv.slice(2);({declare,generate,stress}[stage]||(()=>{throw Error('stage')}))(...args);}
module.exports={PAIRS,CP,WIDTH};
