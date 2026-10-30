// Frozen repeat-map pilot and positional graph. Never fits an Eye key or text.
'use strict';
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const R=require('./related_text_models_20261025.cjs');
const D=require('./isomorph_selection_matched_20261028.cjs');
const B=require('./repetition_structure_20261029.cjs');
const P=require('./fingerprint_catalogue_20261029.cjs');
const F=require('./family_discrimination_20261027.cjs');
const OPEN=require('./idea_marathon_5_20261028.cjs').OPEN;
const ROOT=path.resolve(__dirname,'..'),OUT=path.join(ROOT,'results/repeat_map_20261029'),GEN=path.join(OUT,'generated');
const SEED=202610290138,sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const put=(name,x)=>fs.writeFileSync(path.join(OUT,name),JSON.stringify(x,null,2)+'\n',{flag:'wx'});
function clock(stage){const b=read(path.join(OUT,'CLOCK_BASE.json')),elapsed=(Date.now()-Date.parse(b.start_utc))/1000;R.assert(elapsed<10800,'three-hour cap');const q={stage,utc:new Date().toISOString(),elapsed_awake_s:elapsed,remaining_s:10800-elapsed};fs.appendFileSync(path.join(OUT,'CLOCK.jsonl'),JSON.stringify(q)+'\n');console.log(JSON.stringify(q));return q;}
function frozen(){const p=read(path.join(OUT,'PROTOCOL.json'));R.assert(sha(fs.readFileSync(path.join(OUT,'PROTOCOL.json')))===read(path.join(OUT,'PROTOCOL_SHA.json')).sha256,'protocol');for(let q of p.code_pins)R.assert(sha(fs.readFileSync(path.join(ROOT,q.path)))===q.sha256,'code '+q.path);return p;}
function graph(lengths,H,opening=false){
 const starts=[];let N=0;for(let n of lengths){starts.push(N);N+=n;}
 const par=R.ids(N),root=x=>{while(par[x]!==x){par[x]=par[par[x]];x=par[x];}return x;},edges=new Set();
 const node=(i,t)=>{R.assert(i>=0&&i<lengths.length&&t>=0&&t<lengths[i],'graph position');return starts[i]+t;};
 const join=(a,b)=>{if(a>b)[a,b]=[b,a];if(a===b)return;edges.add(a+','+b);par[root(b)]=root(a);};
 for(let h of H)for(let t=0;t<h.length;t++)join(node(h.i,h.start+t),node(h.j,h.other_start+t));
 if(opening){let k=0;for(let i=0;i<lengths.length;i++)for(let j=i+1;j<lengths.length;j++){let L=R.PREFIX[k++];for(let t=0;t<L;t++)join(node(i,t),node(j,t));}}
 const comps=new Map();for(let n=0;n<N;n++){let r=root(n);if(!comps.has(r))comps.set(r,[]);comps.get(r).push(n);}
 const classes=[...comps.values()].filter(c=>c.length>1),hist={};let pairs=0,rank=0,positions=0;
 for(let c of classes){hist[c.length]=(hist[c.length]||0)+1;pairs+=c.length*(c.length-1)/2;rank+=c.length-1;positions+=c.length;}
 const same=(i,t,j,u)=>root(node(i,t))===root(node(j,u));
 return {node,root,same,edges,classes,starts,N,summary:{positions_constrained:positions,nontrivial_classes:classes.length,singletons:N-positions,class_size_histogram:hist,first_order_equalities:edges.size,all_implied_equalities:pairs,merged_positions:rank}};
}
function precision(g,pt){const flat=pt.flat();let true1=0,trueall=0;for(let edge of g.edges){let [a,b]=edge.split(',').map(Number);true1+=flat[a]===flat[b];}for(let c of g.classes)for(let a=0;a<c.length;a++)for(let b=a+1;b<c.length;b++)trueall+=flat[c[a]]===flat[c[b]];return {first_order_true:true1,first_order_total:g.edges.size,first_order_precision:g.edges.size?true1/g.edges.size:null,closure_true:trueall,closure_total:g.summary.all_implied_equalities,closure_precision:g.summary.all_implied_equalities?trueall/g.summary.all_implied_equalities:null,second_order_true:trueall-true1,second_order_total:g.summary.all_implied_equalities-g.edges.size};}
function recall(g,events){const wanted=new Set();let direct=0,closed=0,copies=0;for(let a=0;a<events.length;a++){let e=events[a],ok=true,has=false;for(let t=0;t<e.tokens.length;t++){let linked=false;for(let b=0;b<events.length;b++)if(a!==b&&events[b].phrase===e.phrase){let f=events[b];has=true;if(g.same(e.body,e.at+t,f.body,f.at+t))linked=true;}if(!linked)ok=false;}if(has&&ok)copies++;for(let b=a+1;b<events.length;b++){let f=events[b];if(e.phrase!==f.phrase)continue;for(let t=0;t<e.tokens.length;t++){let x=g.node(e.body,e.at+t),y=g.node(f.body,f.at+t);if(x>y)[x,y]=[y,x];wanted.add(x+','+y);}}}for(let edge of wanted){let [a,b]=edge.split(',').map(Number);direct+=g.edges.has(edge);closed+=g.root(a)===g.root(b);}return {planted_equalities:wanted.size,direct_recalled:direct,closure_recalled:closed,recall:wanted.size?closed/wanted.size:null,fully_covered_copies:copies,copy_count:events.length};}
function variant(trial){
 const a=B.plant(trial,'R1',.6),r=R.A.rng(SEED+700000000+trial*151);
 if(!a.events.length)return {status:'UNPACKABLE',trial,reason:'zero original motif copies'};
 const q=a.events[0],L=q.tokens.length,lag=Math.max(30,L),eligible=R.ids(9).filter(i=>R.LENGTHS[i]-OPEN[i]-1>=L+lag);
 if(eligible.length<2)return {status:'UNPACKABLE',trial,reason:'fewer than two feasible bodies'};
 const pair=R.sample(eligible,2,r),events=a.events.filter(e=>!pair.includes(e.body)),pt=P.source(trial,0).pt.map(s=>s.slice());
 for(let i of pair){let t=OPEN[i]+1+r.below(pt[i].length-OPEN[i]-L-lag);for(let u of [t,t+lag])events.push({...q,body:i,at:u});}
 for(let e of events)pt[e.body].splice(e.at,L,...e.tokens);
 for(let e of events)R.eq(pt[e.body].slice(e.at,e.at+L),e.tokens);
 R.eq(pt.map(s=>s.length),R.LENGTHS);R.eq(pt.flatMap((s,i)=>pt.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);
 for(let i=0;i<9;i++)R.eq(pt[i].slice(0,OPEN[i]+1),a.pt[i].slice(0,OPEN[i]+1));
 return {...a,pt,events,pair,lag};
}
function shuffled(S,trial,mi){const r=R.A.rng(SEED+900000000+trial*149+mi*1009);let attempts=0;const T=S.map((s,i)=>{let head=s.slice(0,OPEN[i]+1),tail=s.slice(OPEN[i]+1);for(let n=0;n<100000;n++){attempts++;const out=head.concat(R.shuffle(tail,r));if(out.every((x,t)=>!t||x!==out[t-1]))return out;}throw Error('shuffle cap');});R.eq(T.flatMap((s,i)=>T.slice(i+1).map(t=>R.lcp(s,t))),R.PREFIX);for(let i=0;i<S.length;i++)R.eq(S[i].slice().sort((a,b)=>a-b),T[i].slice().sort((a,b)=>a-b));return {S:T,attempts};}
function maxOffsets(H){const by=new Map();for(let h of H){let key=h.i+','+h.j;if(!by.has(key))by.set(key,new Set());by.get(key).add(h.offset);}return Math.max(0,...[...by.values()].map(s=>s.size));}
function controls(){
 const H=[{i:0,j:1,start:1,other_start:0,length:2},{i:1,j:2,start:0,other_start:2,length:2}],g=graph([4,4,4],H);
 R.eq(g.summary,{positions_constrained:6,nontrivial_classes:2,singletons:6,class_size_histogram:{3:2},first_order_equalities:4,all_implied_equalities:6,merged_positions:4});
 R.assert(g.same(0,1,2,2));R.assert(!g.same(0,1,0,2));
 const p=precision(g,[[9,1,2,8],[1,2,4,5],[8,7,1,3]]);R.eq([p.first_order_true,p.closure_true],[3,4]);
 // Independent adjacency BFS, including random overlaps, must match union-find.
 let pairs=0;const r=R.A.rng(SEED);for(let n=0;n<120;n++){let H=[];for(let j=0;j<8;j++)H.push({i:r.below(3),j:r.below(3),start:r.below(5),other_start:r.below(5),length:1+r.below(4)});let a=graph([8,8,8],H),adj=Array.from({length:24},()=>[]);for(let e of a.edges){let [x,y]=e.split(',').map(Number);adj[x].push(y);adj[y].push(x);}for(let x=0;x<24;x++){let seen=new Set([x]),todo=[x];while(todo.length){let u=todo.pop();for(let v of adj[u])if(!seen.has(v)){seen.add(v);todo.push(v);}}for(let y=0;y<24;y++){R.eq(a.root(x)===a.root(y),seen.has(y));pairs++;}}}
 return {hand_graph:true,false_equality_precision:true,independent_BFS_cases:120,compared_pairs:pairs};
}
function pilot(){
 frozen();clock('stage1_packing_start');const checks=controls(),packing=[];
 for(let t=0;t<200;t++){const p=variant(8810000+t);packing.push({trial:8810000+t,status:p.status,lag:p.lag,pair:p.pair});}
 const fit=packing.filter(q=>q.status==='ok').length;put('PACKING.json',{n:200,fit,pass:fit>=180,no_encryption:true,rows:packing});clock('stage1_packing_complete');
 if(fit<180){put('PILOT.json',{status:'STOP_PACKING',packing_fit:fit,gateA:null,gateB:null,controls:checks});return;}
 clock('stage1_precision_and_null_start');const rows=[],fd=fs.openSync(path.join(GEN,'PILOT_PACKETS.jsonl'),'wx');
 for(let group of ['cycle3_R1','full_xgak_R1','multi_copy'])for(let t=0;t<32;t++){
  const mi=group==='cycle3_R1'?3:group==='full_xgak_R1'?4:t<16?3:4,trial=(group==='multi_copy'?8830000:8820000)+t;
  const p=group==='multi_copy'?variant(trial):B.plant(trial,'R1',.6);R.assert(p.status==='ok','pilot packing failure');
  const k=P.makeKey(B.cells[mi],p.alphabet.length,trial+3000000),S=p.pt.map(s=>F.encode(k,s));S.forEach((s,i)=>R.eq(F.decode(k,s),p.pt[i]));
  const H=D.detect(S).canonical,g=graph(S.map(s=>s.length),H),z=shuffled(S,trial,mi),HN=D.detect(z.S).canonical,gn=graph(z.S.map(s=>s.length),HN);
  const row={group,t,mi,mechanism:B.cells[mi].name,trial,passages:H.length,max_offsets:maxOffsets(H),...g.summary,...precision(g,p.pt),...recall(g,p.events),null:{passages:HN.length,max_offsets:maxOffsets(HN),...gn.summary,shuffle_attempts:z.attempts},variant_pair:p.pair,variant_lag:p.lag};rows.push(row);
  fs.writeSync(fd,JSON.stringify({group,t,trial,mi,S,H,pt:p.pt,events:p.events,nullS:z.S,nullH:HN})+'\n');
  if(t===31)clock('stage1_'+group+'_complete');
 }fs.closeSync(fd);
 const sum=(list,key)=>list.reduce((s,q)=>s+q[key],0),train=rows.filter(q=>q.t<16),test=rows.filter(q=>q.t>=16);
 const candidates=[0,...train.flatMap(q=>[q.all_implied_equalities+1,q.null.all_implied_equalities+1])].sort((a,b)=>a-b);
 const score=(a,threshold)=>a.reduce((s,q)=>s+(q.all_implied_equalities>=threshold)+(q.null.all_implied_equalities<threshold),0);
 let threshold=0,best=-1;for(let c of candidates){let s=score(train,c);if(s>best){best=s;threshold=c;}}
 const a=sum(rows,'first_order_true')/sum(rows,'first_order_total'),ratio=rows.reduce((s,q)=>s+q.null.all_implied_equalities,0)/sum(rows,'all_implied_equalities'),accuracy=score(test,threshold)/(test.length*2);
 const stats=list=>({n:list.length,first_order_true:sum(list,'first_order_true'),first_order_total:sum(list,'first_order_total'),first_order_precision:sum(list,'first_order_true')/sum(list,'first_order_total'),closure_true:sum(list,'closure_true'),closure_total:sum(list,'closure_total'),closure_precision:sum(list,'closure_true')/sum(list,'closure_total'),second_order_true:sum(list,'second_order_true'),second_order_total:sum(list,'second_order_total'),planted_equalities:sum(list,'planted_equalities'),direct_recalled:sum(list,'direct_recalled'),closure_recalled:sum(list,'closure_recalled'),recall:sum(list,'closure_recalled')/sum(list,'planted_equalities'),at_least3_offsets:list.filter(q=>q.max_offsets>=3).length,null_all_equalities:list.reduce((s,q)=>s+q.null.all_implied_equalities,0)});
 const out={status:a>=.9&&ratio<=.2&&accuracy>=.8?'PASS':'STOP_GATE_FAILURE',gateA:{precision:a,threshold:.9,pass:a>=.9},gateB:{null_to_plant_equality_ratio:ratio,ratio_limit:.2,classifier_threshold:threshold,training_correct:best,training_n:96,test_correct:score(test,threshold),test_n:96,accuracy,pass:ratio<=.2&&accuracy>=.8,split:'first16/group train, last16/group test; baseline source trials paired between mechanisms, not independent'},packing_fit:fit,controls:checks,pooled:stats(rows),groups:['cycle3_R1','full_xgak_R1','multi_copy'].map(group=>({group,...stats(rows.filter(q=>q.group===group))})),rows};
 put('PILOT.json',out);clock('stage1_complete_'+out.status);console.log(JSON.stringify({status:out.status,gateA:out.gateA,gateB:out.gateB,groups:out.groups}));
}
function repeats(g,lengths){const out=[];for(let i=0;i<lengths.length;i++)for(let lag=1;lag<lengths[i];lag++){let start=null;for(let t=0;t<=lengths[i]-lag;t++){const yes=t<lengths[i]-lag&&g.same(i,t,i,t+lag);if(yes&&start===null)start=t;if(!yes&&start!==null){out.push({body:i,name:R.NAMES[i],lag,start,end:t,other_start:start+lag,other_end:t+lag,span:t-start});start=null;}}}return out;}
function classes(g){return g.classes.map(c=>c.map(n=>{let i=g.starts.findLastIndex(s=>s<=n);return {body:i,name:R.NAMES[i],position:n-g.starts[i]};}));}
function selfDetect(S){
 const cuts=D.trimStarts(S),hits=[];
 for(let i=0;i<S.length;i++){
  const x=S[i];
  for(let off=1;off<x.length;off++){
   const lo=cuts[i],hi=x.length-off;if(hi-lo<24)continue;
   let e=lo,last=-1,distinct=0,ident=0,map=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1),cnt=new Int16Array(83);
   for(let s=lo;s<hi;s++){
    while(e<hi){const a=x[e],b=x[e+off];if((map[a]>=0&&map[a]!==b)||(rev[b]>=0&&rev[b]!==a))break;if(!cnt[a]){map[a]=b;rev[b]=a;distinct++;}cnt[a]++;ident+=a===b;e++;}
    const L=e-s,strength=L-distinct;
    if(e>last){if(L>=24&&4*ident<=L&&strength>=3){const arrows=Array.from(map,(v,k)=>[k,v]).filter(([k,v])=>v>=0);hits.push({i,j:i,start:s,end:e,other_start:s+off,other_end:e+off,offset:off,length:L,strength,distinct,literal_equalities:ident,arrows});}last=e;}
    const a=x[s],b=x[s+off];cnt[a]--;ident-=a===b;if(!cnt[a]){map[a]=-1;rev[b]=-1;distinct--;}
   }
  }
 }return hits;
}
function implied(h,g){let n=0;for(let t=0;t<h.length;t++)n+=g.same(h.i,h.start+t,h.j,h.other_start+t);return {implied_positions:n,fully_implied:n===h.length};}
function stage2(){
 frozen();R.assert(read(path.join(OUT,'PILOT.json')).status==='PASS','pilot gate');clock('stage2_read_and_map_start');
 const mapFile=path.join(ROOT,'results/passage_map_group_structure_20261029/MAPS.json'),inputFile=path.join(ROOT,'data/derived/messages.json');
 const mb=fs.readFileSync(mapFile),ib=fs.readFileSync(inputFile),maps=JSON.parse(mb),data=JSON.parse(ib).messages,S=R.NAMES.map(n=>data[n].values.slice(1));
 R.eq(S.map(s=>s.length),R.LENGTHS);const H=D.detect(S).canonical;R.eq(H.length,18);
 R.eq(H.map(h=>[h.i,h.j,h.start,h.end,h.other_start,h.other_end]),maps.map(h=>[h.i,h.j,h.start,h.end,h.other_start,h.other_end]));
 const lens=S.map(s=>s.length),g=graph(lens,maps),opening=graph(lens,[],true),combined=graph(lens,maps,true),rr=repeats(g,lens),cr=repeats(combined,lens);
 const freeEdges=maps.flatMap(h=>R.ids(h.length).map(t=>({i:h.i,j:h.j,start:h.start+t,other_start:h.other_start+t,length:1}))).filter(h=>h.start>OPEN[h.i]&&h.other_start>OPEN[h.j]);
 const free=graph(lens,freeEdges),marginal=combined.summary.merged_positions-opening.summary.merged_positions;
 fs.writeFileSync(path.join(GEN,'EYE_INPUT.json'),JSON.stringify(S)+'\n',{flag:'wx'});
 put('EYE_REPEAT_MAP.json',{status:'COMPLETE_CONDITIONAL_MODEL_IMPLICATION',utc:new Date().toISOString(),indexing:'zero-based c1, end exclusive; add1 for original c0 indices',source_maps_sha256:sha(mb),ciphertext_sha256:sha(ib),passages:18,detector_exact_replay:true,names:R.NAMES,lengths:lens,cuts:D.trimStarts(S),passage_only:{...g.summary,classes:classes(g),same_body_repeats:rr},opening_layer:{...opening.summary,rule:'separate exact published prefix tree, not passage evidence'},combined:{...combined.summary,same_body_repeats:cr},free_budget:{free_positions:867,passage_only_free_endpoint_merges:free.summary.merged_positions,marginal_merges_after_openings:marginal,copied_fraction:marginal/867,rough_bits_per_character:1.5,rough_bit_reduction:marginal*1.5,rule:'rank of combined graph minus rank of opening-only graph; graph is a conditional equality model, not recovered plaintext'},conditionality:'First-order pilot91.37% does not establish every Eye passage as plaintext equality; overlapping false edges can greatly amplify closure errors. Transitive isomorphs are tautologies, not evidence.'});
 clock('stage2_complete');console.log(JSON.stringify({passages:18,passage_only:g.summary,opening:opening.summary,combined:combined.summary,repeats:rr,free_budget:marginal}));
}
function countRepeat(text,lag,span){let count=0,longest=0,run=0;for(let t=text.length-lag-1;t>=0;t--){run=text[t]===text[t+lag]?run+1:0;if(run>longest)longest=run;if(run>=span)count++;}const eligible=Math.max(0,text.length-lag-span+1);return {count,eligible_starts:eligible,per_million_positions:count/text.length*1e6,per_million_eligible_starts:eligible?count/eligible*1e6:null,longest_exact_repeat:longest};}
function stage4(){
 frozen();R.assert(fs.existsSync(path.join(OUT,'SELF_ISOMORPHS.json')),'stage3 checkpoint required');clock('stage4_plausibility_start');const map=read(path.join(OUT,'EYE_REPEAT_MAP.json')),rr=map.passage_only.same_body_repeats;
 const checks=[];for(let text of ['ABABABAB','ABCXABCY','A A A A','ABCDEFGHI'])for(let lag=1;lag<text.length;lag++)for(let span=1;span<text.length;span++){let expected=0;for(let t=0;t+lag+span<=text.length;t++)expected+=text.slice(t,t+span)===text.slice(t+lag,t+lag+span);R.eq(countRepeat(text,lag,span).count,expected);checks.push(1);}
 const books=B.load().map(b=>({book:b.book,language:b.language,source_path:b.path,source_sha256:b.sha256,normalized_positions:b.text.length,repeats:rr.map(q=>({name:q.name,lag:q.lag,span:q.span,...countRepeat(b.text,q.lag,q.span)}))}));
 put('PLAUSIBILITY.json',{status:'COMPLETE_CONDITIONAL_MODEL_IMPLICATION',normalization:'Unchanged pinned-book Gutenberg stripping, uppercase and language alphabet runs separated by one space; spaces included',rate_definition:'All eligible start positions for exact self-repeat length>=span; overlapping starts retained. Per-million-positions denominator is whole normalized book length; eligible denominator also shown.',books,controls:{brute_force_counting_comparisons:checks.length,pass:true},free_budget:map.free_budget,pattern:'Only W1 lag30/span25 and E2 lag35/span25 are implied. Each span is shorter than its lag: no forced periodicity. Copy gaps are5 and10 characters. Neither a lag5 repeat nor a verse/list/prose classification follows logically. Four aligned copies of one25-character segment across the two bodies follow under the equality premise.',no_fitted_text:true,no_corpus_passages_emitted:true});clock('stage4_complete');console.log(JSON.stringify({books:books.map(b=>({book:b.book,n:b.normalized_positions,repeats:b.repeats})),budget:map.free_budget}));
}
module.exports={graph,precision,recall,variant,shuffled,maxOffsets,controls,clock,frozen,repeats,selfDetect,implied,countRepeat,ROOT,OUT,GEN,put};
if(require.main===module){if(process.argv[2]==='pilot')pilot();else if(process.argv[2]==='stage2')stage2();else if(process.argv[2]==='stage4')stage4();else throw Error('command');}
