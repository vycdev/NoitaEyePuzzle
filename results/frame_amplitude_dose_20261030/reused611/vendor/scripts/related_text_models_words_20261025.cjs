// Explicit equal-length, corpus-selected opening-word substitutions.
'use strict';
const R=require('./related_text_models_20261025.cjs'),fs=require('fs'),path=require('path');
const FAMS=['shared_2','shared_3','shared_5'];
const CELLS=[{mode:'none',rate:0},...['char','word_equal','mixed'].flatMap(mode=>[.01,.04,.12].map(rate=>({mode,rate}))),{mode:'word_variable',rate:.04},{mode:'indel',rate:.04}].map((c,id)=>({id,...c}));
const PAIRS=[[0,1],[0,2],[1,2],[6,7],[6,8],[7,8]],CP=[24,24,24,20,20,20];
function poisson(mu,r){let p=1,n=0;do{n++;p*=Math.max(1e-12,(r.below(1000000000)+.5)/1000000000);}while(p>Math.exp(-mu));return n-1;}
function modify(text,start,c,cell,r){
 let out=text,events=[],mu=cell.rate*110/(cell.mode==='char'?1:cell.mode==='indel'?3:5),N=cell.mode==='none'?0:poisson(mu,r);
 for(let z=0;z<N;z++){
  let mode=cell.mode==='mixed'?(r.below(2)?'char':'word_equal'):cell.mode;
  if(mode==='char'){
   let at=start+r.below(Math.min(130,out.length-start)),a=c.alphabet[r.below(c.alphabet.length)];while(a===out[at])a=c.alphabet[r.below(c.alphabet.length)];events.push({op:mode,at,before:out[at],after:a});out=out.slice(0,at)+a+out.slice(at+1);
  }else if(mode==='indel'){
   let at=start+r.below(Math.min(130,out.length-start)),n=1+r.below(8),insert=!!r.below(2),frag=insert?(' '+c.words[r.below(c.words.length)]+' ').slice(0,n):out.slice(at,at+n);out=out.slice(0,at)+(insert?frag:'')+out.slice(at+(insert?0:frag.length));events.push({op:insert?'insert':'delete',at,size:frag.length});
  }else{
   let matches=[...out.matchAll(/\S+/g)].filter(m=>m.index>=start&&m.index<start+130);if(!matches.length)continue;
   let m=matches[r.below(matches.length)],before=m[0],bank=mode==='word_equal'?c.bylen[before.length]:c.words;if(!bank||bank.length<2)continue;let after=bank[r.below(bank.length)];while(after===before)after=bank[r.below(bank.length)];out=out.slice(0,m.index)+after+out.slice(m.index+before.length);events.push({op:mode,at:m.index,before,after});
  }
 }
 return {text:out,events};
}
function forkInfo(c,p,cp){
 const t=c.text.slice(p,p+700),start=t.lastIndexOf(' ',cp)+1,end=t.indexOf(' ',cp),word=t.slice(start,end),prefix=word.slice(0,cp-start),bank=(c.bylen[word.length]||[]).filter(w=>w.startsWith(prefix));let groups={};for(let w of bank)(groups[w[cp-start]]??=[]).push(w);
 return {start,end,word,prefix,groups,eligible:Object.keys(groups).length>=3};
}
function source(c,cell,r){
 let natural,info,tries=0;
 for(;;){natural=R.A.source(c,r);info=[[0,1,2],[6,7,8]].map((g,gi)=>g.map(i=>({i,...forkInfo(c,natural.positions[i],gi?20:24)})).filter(v=>v.eligible));tries++;if(info.every(g=>g.length))break;R.assert(tries<10000,'No equal-word-root source within cap');}
 let texts=natural.positions.map((p,i)=>c.text.slice(p,p+700)),prefixEnds=[24,24,24,5,9,5,20,20,20].map((cp,i)=>texts[i].indexOf(' ',cp)),roots=[];
 for(let [gi,group] of [[0,[0,1,2]],[1,[6,7,8]]]){
  let base=info[gi][r.below(info[gi].length)],words=R.sample(Object.keys(base.groups).sort(),3,r).map(a=>{let bank=base.groups[a];return bank[r.below(bank.length)];}),template=texts[base.i];
  for(let [ix,i] of group.entries()){texts[i]=template.slice(0,base.start)+words[ix]+template.slice(base.end);prefixEnds[i]=base.end;}
  roots.push({members:group,source_position:natural.positions[base.i],start:base.start,end:base.end,original:base.word,replacements:words,available_branch_letters:Object.keys(base.groups).length});
 }
 let edits=[],plaintext=[];
 for(let i=0;i<9;i++){let e=modify(texts[i],prefixEnds[i]+1,c,cell,r);texts[i]=e.text.slice(0,R.LENGTHS[i]);edits.push(e.events);plaintext.push([...texts[i]].map(v=>c.alphabet.indexOf(v)));R.assert(texts[i].length===R.LENGTHS[i]);}
 let cp=[];for(let i=0;i<9;i++)for(let j=i+1;j<9;j++)cp.push(R.lcp(plaintext[i],plaintext[j]));R.eq(cp,R.PREFIX);
 return {plaintext,texts,edits,roots,natural_positions:natural.positions,source_attempts:tries};
}
function masks(p,ct){
 let v=[];for(let [pi,[i,j]] of PAIRS.entries())for(let t=CP[pi];t<Math.min(ct[i].length,ct[j].length);t++)v.push(+(ct[i][t]===ct[j][t]),+(p.plaintext[i][t]!==p.plaintext[j][t]));return v;
}
function declare(){
 R.guard('equal-word-root source correction declaration before new draws');R.put('WORD_ROOT_PROTOCOL.json',{created_utc:new Date().toISOString(),reason:'The earlier word cells had source-natural opening-word replacements of potentially unequal lengths; only their additional word substitutions were equal-length. Character cells win the mean score but the complete-mask diagnostic fails. Test a generic, explicitly equal-length corpus-word opening replacement without choosing a word length, edit position, spelling, class pattern or key from Eye masks.',families:FAMS,cells:CELLS,sets_per_cell:384,split:{training:128,calibration:128,audit:128},source:'Use the same exact natural opening tree. Within each opening triple choose uniformly among its source bases admitting >=3 distinct fork-letter branches among corpus words of the same length and matching pre-fork word prefix. Choose3 branch letters then one word per branch uniformly. Preserve the rest of that natural base. Rejection samples only this declared source-language eligibility; cap10000. Corpus membership and lengths checked, source choices before random keys. Singleton bases stay independent.',additional_edits:'Poisson rates .01/.04/.12; whole words selected uniformly among words beginning within130 chars after the opening word. word_equal preserves length, char is single-letter replacement, mixed equal char/word_equal choices with mean-size5 event rate. Two .04 variable-word and indel controls. Final Eye lengths crop tails. No fixed four-letter replacements or Eye-selected edit sites.',source_limit:'The opening-word eligibility further conditions the existing17EN/3FI root pool; record rejection counts and all sampled root words only in ignored source controls.',analysis:'Same frozen532-column14-group metric,128 train/128cal/128audit. Full6-pair mask HMM negative log likelihood trained on literal differences/classes is a separate dependence check, calibrated on simulations from the same cell. Both are required; original results remain unchanged. Lowest-distance eligible source cells selected for independent fresh validation; no eye-key fitting. New source menu is exploratory following earlier failed model, not blind confirmation.',seed_rule:'Source SEED+4200000000+cell*100003+trial*107; key SEED+4300000000+familyIndex*900001+cell*100003+trial*109.',source_sha256:R.sha(fs.readFileSync(__filename)),original_key_gate_credit_or_change:0});console.log(JSON.stringify({cells:CELLS.length,families:FAMS.length,sets:CELLS.length*FAMS.length*384}));
}
function controls(){
 R.guard('equal-word-root public source controls before new target scoring');let rows=[];
 for(let lang of ['en','fi'])for(let cell of CELLS){let c=R.corpora()[lang],p=source(c,cell,R.A.rng(R.SEED+cell.id*31+(lang==='fi'?1:0)));for(let root of p.roots){R.assert(root.replacements.every(w=>c.words.includes(w)&&w.length===root.original.length));}
  for(let f of FAMS){let key=R.key(f,c.alphabet.length,R.A.rng(R.SEED+cell.id*37+FAMS.indexOf(f)*41+(lang==='fi'?1:0)),c),ct=p.plaintext.map(x=>R.encode(key,x));ct.forEach((x,i)=>{R.eq(R.decode(key,x),p.plaintext[i]);R.assert(x.every((v,t)=>!t||v!==x[t-1]));});if(cell.id%4===0)rows.push({lang,cell,family:f,source:p,key,ciphertext:ct,features:R.features(ct)});}
 }
 R.put('generated/WORD_ROOT_CONTROLS.json',rows);R.put('WORD_ROOT_JS_CONTROLS.json',{status:'PASS',source_packets:24,encoder_message_roundtrips:648,oracle_packets:rows.length,created_utc:new Date().toISOString()});console.log(JSON.stringify(R.get('WORD_ROOT_JS_CONTROLS.json')));
}
function simulate(f,nArg,batch='main',onlyCellArg){
 R.guard('equal-word-root simulations '+f+' '+batch);R.assert(R.get('WORD_ROOT_PYTHON_CONTROLS.json').status==='PASS');let cells=onlyCellArg===undefined?CELLS:[CELLS[+onlyCellArg]],N=nArg?+nArg:384,D=R.schema().names.length,all=[];
 for(let cell of cells){let b=Buffer.alloc(N*D*4),m=Buffer.alloc(N*510*2),q={same:0,different:0},checks=[],attempts=0;
  for(let t=0;t<N;t++){
   if(t%32===0)R.guard();let lang=t%2?'fi':'en',c=R.corpora()[lang],seedextra=batch==='main'?0:100000000,p=source(c,cell,R.A.rng(R.SEED+4200000000+seedextra+cell.id*100003+t*107)),key=R.key(f,c.alphabet.length,R.A.rng(R.SEED+4300000000+seedextra+FAMS.indexOf(f)*900001+cell.id*100003+t*109),c),ct=p.plaintext.map(x=>R.encode(key,x)),ft=R.features(ct),mv=masks(p,ct);attempts+=p.source_attempts;
   for(let j=0;j<D;j++)b.writeFloatLE(ft[j],(t*D+j)*4);for(let j=0;j<mv.length;j++)m[t*1020+j]=mv[j];
   if(t<(batch==='main'?128:1024))for(let [pi,[i,j]] of PAIRS.entries())for(let at=CP[pi]+1;at<Math.min(ct[i].length,ct[j].length);at++)if(p.plaintext[i][at]!==p.plaintext[j][at]){q.different++;q.same+=key.classes[p.plaintext[i][at]]===key.classes[p.plaintext[j][at]];}
   if(t<2)checks.push({lang,cell,family:f,source:p,key,ciphertext:ct,features:ft});
  }
  let name='WORDS_'+batch+'_'+f+'_'+cell.id;fs.writeFileSync(path.join(R.GEN,name+'.f32'),b,{flag:'wx'});fs.writeFileSync(path.join(R.GEN,name+'_MASKS.u8'),m,{flag:'wx'});R.put('generated/'+name+'_CHECKS.json',checks);let rec={status:'COMPLETE',family:f,cell,sets:N,source_attempts:attempts,q_training:q,features:D,feature_bytes:b.length,feature_sha256:R.sha(b),mask_bytes:m.length,mask_sha256:R.sha(m),completed_utc:new Date().toISOString()};R.put(name+'.json',rec);all.push(rec);console.log(JSON.stringify({family:f,cell:cell.id,sets:N,batch}));
 }
 if(batch==='main')R.put('WORDS_'+f+'.json',{status:'COMPLETE',sets:all.length*N,cells:all.length,completed_utc:new Date().toISOString()});
}
module.exports={source,FAMS,CELLS,PAIRS,CP};
if(require.main===module){let [stage,...args]=process.argv.slice(2);({declare,controls,simulate}[stage]||(()=>{throw Error('stage')}))(...args);}
