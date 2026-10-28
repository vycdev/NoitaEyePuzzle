// Five synthetic mechanism preflights. Reuse primary endpoints; no new Eye statistics/p-values.
'use strict';
const D=require('./isomorph_selection_matched_20261028.cjs'),M=require('./idea_marathon_5_20261028.cjs'),R=require('./related_text_models_20261025.cjs'),fs=require('fs'),path=require('path');
const compose=(a,b)=>b.map(x=>a[x]);
function inverse(a){let b=[];a.forEach((v,i)=>b[v]=i);return b;}
function power(a,n){let b=R.ids(83);for(let k=0;k<n;k++)b=compose(a,b);return b;}
function cycle(r){let order=R.shuffle(R.ids(83),r),a=[];order.forEach((x,i)=>a[x]=order[(i+1)%83]);return a;}
function charts(model,r){
 if(model==='U1')return R.ids(3).map(()=>R.shuffle(R.ids(83),r));
 if(model==='U2'){let S=cycle(r),T=R.shuffle(R.ids(83),r);return [R.ids(83),power(S,6),T];}
 if(model==='U3')return R.ids(3).map(()=>R.shuffle(R.ids(83),r));
 if(model==='U4')return R.ids(3).map(()=>{let a=R.ids(83);for(let k=0;k<3;k++){let n=2+r.below(82);a=a.slice(0,n).reverse().concat(a.slice(n));}return a;});
 if(model==='U5'){let k=R.key('full_xgak',27,r,{alphabet:'ABCDEFGHIJKLMNOPQRSTUVWXYZ '}),words=[[0],[1,2],[0,2,1]];return words.map(word=>word.reduce((a,b)=>compose(a,k.actions[b]),R.ids(83)));}
 throw Error('model');
}
function tinyEncoder(model,g,seed){
 const word=R.ids(26).concat([2,7,11,5]);let pt=[],context=[],ct=[];
 if(model==='U5'){pt=word.concat([26],word);let key=R.key('full_xgak',27,R.A.rng(seed),{alphabet:'ABCDEFGHIJKLMNOPQRSTUVWXYZ '});return {plaintext:pt,ciphertext:R.encode(key,pt),program:'existing full_xgak: per-letter permutation update followed by fixed-slot emission',existing_encoder_alias:true};}
 if(model==='U1')pt=word.concat([26,1,26],word,[26,2,26],word,[26]);
 if(model==='U2')pt=word.concat([26],...[1,2,3,4,5].map(a=>[a,26]),word,[26],word,[26]);
 if(model==='U3'||model==='U4')pt=word.concat([26],word,[26],word,[26]);
 let register=0,hash=0,q=0,S=model==='U2'?power(g[1],14):null,T=g[2];
 for(let a of pt){let chart,c;
  if(model==='U1'){c=register;chart=g[c];}
  else if(model==='U2'){c=q;chart=compose(power(T,Math.floor(q/7)),power(S,q%7));}
  else{c=q%3;chart=g[c];}
  context.push(c);ct.push(chart[a]);if(a===26){if(model==='U1'){register=hash%3;hash=0;}else q++;}else hash+=a;
 }
 if(model==='U1')R.eq([context[0],context[33],context[66]],[0,1,2]);
 if(model==='U2')R.eq([context[0],context[41],context[72]],[0,6,7]);
 return {plaintext:pt,ciphertext:ct,context_by_token:context,program:model==='U1'?'register<-sum(word tokens) mod3 at space; emit chart_register(token)':model==='U2'?'word odometer q++; chart=T^floor(q/7) o S^(q mod7), constant during each word':model==='U3'?'copy production emits same30-token motif under three context charts':'each word packet uses its supplied3-prefix-reversal chart; context=q mod3',universal_no_double_guarantee:false,sample_has_no_doubles:ct.every((x,t)=>!t||x!==ct[t-1])};
}
M.clock('stage3 before five supplemental mechanism preflights');const scope=M.read('ADDITIONAL_MECHANISM_SCOPE.json'),rows=[];
for(let [index,model]of ['U1','U2','U3','U4','U5'].entries()){let noncommuting=0,closures=0,minCommutator=83,maxCommutator=0,sample,partialFixtures=0,partialOpportunities=0,partialFailures=0,witness;
 for(let trial=0;trial<2048;trial++){let seed=M.SEED+700000000+index*900001+trial*131,g=charts(model,R.A.rng(seed));if(trial===0)sample=tinyEncoder(model,g,seed);let A=compose(g[1],inverse(g[0])),C=compose(g[2],inverse(g[1])),E=compose(g[2],inverse(g[0]));let good=0,bad=0;for(let x=0;x<83;x++){good+=+(C[A[x]]===E[x]);bad+=+(C[A[x]]!==A[C[x]]);}R.assert(good===83);let am=new Map(R.ids(26).map(x=>[g[0][x],g[1][x]])),cm=new Map(R.ids(26).map(x=>[g[1][x],g[2][x]])),localDen=0,localFail=0;for(let x=0;x<83;x++)if(am.has(x)&&cm.has(x)&&cm.has(am.get(x))&&am.has(cm.get(x))){localDen++;localFail+=+(cm.get(am.get(x))!==am.get(cm.get(x)));}partialFixtures+=+(localFail>0);partialOpportunities+=localDen;partialFailures+=localFail;
  if(model!=='U5'&&!witness&&localFail>0){let candidate=tinyEncoder(model,g,seed);if(candidate.sample_has_no_doubles){let starts=model==='U1'?[0,33,66]:model==='U2'?[0,41,72]:[0,31,62],windows=starts.map(s=>candidate.ciphertext.slice(s,s+30)),found=D.detect(windows);if(found.canonical.length===3&&found.canonical.every(h=>h.length===30)){witness={trial,seed,noncommuting_partial_labels:localFail,partial_opportunities:localDen,word_starts:starts,windows,detected_passages:found.canonical};sample=candidate;}}}
  closures+=good;noncommuting+=+(bad>0);minCommutator=Math.min(minCommutator,bad);maxCommutator=Math.max(maxCommutator,bad);}
 R.assert(noncommuting>0);if(model!=='U5')R.assert(witness,'visible noncommuting detector witness');rows.push({id:model,fixtures:2048,exact_chart_triangles:2048,closure_labels:closures,noncommuting_fixtures:noncommuting,commutator_failures_per_fixture:{min:minCommutator,max:maxCommutator},matched_endpoint:scope.models[model].matched_endpoint,matched_null_N:16384,partial_noncommuting_fixtures:partialFixtures,partial_commutator_opportunities:partialOpportunities,partial_commutator_failures:partialFailures,visible_detector_witness:witness||null,tiny_encoder_sample:sample,outcome:model==='U5'?'ALIAS: existing full_xgak action-table mechanism;0newciphercoverage':'UNCLEAR for Eye mechanism; constructive noncommuting-consistent feasibility passes',no_new_pvalue:true});M.clock('stage3 '+model+' synthetic preflight checkpoint');}
// Irregular increments in a single cyclic wheel remain powers of one permutation.
let wheel=cycle(R.A.rng(M.SEED+710000000)),a=power(wheel,6),c=power(wheel,13);R.assert(R.ids(83).every(x=>a[c[x]]===c[a[x]]));
const witness=M.read('CONTEXT_WINDOW_ENCODER.json');R.assert(witness.expected_offsets.every(x=>witness.detected_offsets.includes(x)));
M.put('ADDITIONAL_MECHANISM_PREFLIGHTS.json',{scope_sha256:M.sha(fs.readFileSync(path.join(M.OUT,'ADDITIONAL_MECHANISM_SCOPE.json'))),models:rows,total_fixtures:rows.reduce((s,x)=>s+x.fixtures,0),single_wheel_control:{commutator_failures:0,rule:'Irregular stepping alone in one cyclic group remains commuting; an independent second action is needed for this nonabelian construction.'},copy_grammar_offsets:witness.expected_offsets,initial_catalog_new_count:10,audited_catalog_new_count:9,novelty_correction:{id:'U5',from:true,to:false,reason:'Permutation action-table interpreter is the already-present full_xgak encoder. A differently described short word program does not establish a new cipher mechanism.'},limits:'Existence witnesses, not complete candidate ciphers: chart selection alone does not impose the full nine-message opening/no-double/source law. Existing primary endpoint/null references add no independent statistical evidence; no new Eye statistic or significance test, no key/plaintext fit or gate credit.'});M.clock('stage3 supplemental preflights complete');console.log(JSON.stringify(rows));
