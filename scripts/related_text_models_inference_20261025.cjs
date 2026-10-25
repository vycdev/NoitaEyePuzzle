// Fresh validation and supervised edit-map controls; no Eye key fitting.
'use strict';
const R=require('./related_text_models_20261025.cjs'),fs=require('fs'),path=require('path');
const {ids,assert,eq,get,put,guard,GEN,ROOT,SEED,A}=R;
const OFF=16,OFFS=ids(2*OFF+1).map(x=>x-OFF);
function alignment(x,y){
 const n=x.length,m=y.length,W=m+1,d=new Uint16Array((n+1)*W),back=new Uint8Array(d.length);
 for(let i=1;i<=n;i++){d[i*W]=i;back[i*W]=2;}for(let j=1;j<=m;j++){d[j]=j;back[j]=3;}
 for(let i=1;i<=n;i++)for(let j=1;j<=m;j++){
  let z=i*W+j,diag=d[z-W-1]+ +(x[i-1]!==y[j-1]),up=d[z-W]+1,left=d[z-1]+1;
  if(diag<=up&&diag<=left){d[z]=diag;back[z]=1;}else if(up<=left){d[z]=up;back[z]=2;}else{d[z]=left;back[z]=3;}
 }
 let endi=n,endj=m,cost=d[n*W+m];
 // Only trailing overhangs are censored. A full sequence must reach its end.
 for(let j=0;j<=m;j++)if(d[n*W+j]<cost||(d[n*W+j]===cost&&n+j>endi+endj)){endi=n;endj=j;cost=d[n*W+j];}
 for(let i=0;i<=n;i++)if(d[i*W+m]<cost||(d[i*W+m]===cost&&i+m>endi+endj)){endi=i;endj=m;cost=d[i*W+m];}
 let kind=new Int8Array(n).fill(5),mapping=new Int16Array(n).fill(-1),gap=new Uint8Array(n+1),i=endi,j=endj;
 while(i||j){let op=back[i*W+j];if(op===1){i--;j--;mapping[i]=j;kind[i]=x[i]===y[j]?0:1;}else if(op===2){i--;kind[i]=2;}else if(op===3){j--;gap[i]++;}else throw Error('alignment backtrace');}
 let size=new Uint8Array(n),offset=new Int16Array(n),baseKind=kind.slice();
 for(let t=0;t<n;){let u=t+1;while(u<n&&kind[u]===kind[t])u++;if(kind[t]===1||kind[t]===2)for(let q=t;q<u;q++)size[q]=Math.min(17,u-t);t=u;}
 let last=0;for(let t=0;t<n;t++){
  if(mapping[t]>=0)last=mapping[t]-t;offset[t]=last;
  if(gap[t]){kind[t]=kind[t]===0?3:kind[t]===5?5:4;size[t]=Math.min(17,Math.max(size[t],gap[t]));}
 }
 return {kind,mapping,gap,size,offset,baseKind,cost,endi,endj};
}
function featNames(){
 let names=[];for(let off of OFFS)for(let radius of [0,2,6,12])names.push('equal_offset'+off+'_radius'+radius);
 for(let off of OFFS)names.push('global_equality_offset'+off);
 names.push('index','distance_after_fork','length_x','length_y','length_y_minus_x','prefix_length','fraction_x','same_run_left','same_run_right','previous_equal_distance','next_equal_distance','best_local_offset','best_local_count','second_best_local_count','best_global_offset','best_global_count');
 for(let lag=1;lag<=8;lag++)names.push('recurrence_x_lag'+lag,'recurrence_y_lag'+lag);
 for(let off of [-8,-6,-4,-2,0,2,4,6,8])names.push('isomorph_conflicts_offset'+off,'isomorph_strength_offset'+off);
 return names;
}
function pairContext(x,y){
 let n=x.length,m=y.length,cp=R.lcp(x,y),prefix=[],global=[];
 for(let off of OFFS){let a=new Uint16Array(n+1),h=0,den=0;for(let t=0;t<n;t++){a[t+1]=a[t]+ +(t+off>=0&&t+off<m&&x[t]===y[t+off]);if(t>=cp&&t+off>=cp&&t+off<m){h+=x[t]===y[t+off];den++;}}prefix.push(a);global.push(Math.round(100*h/Math.max(1,den)));}
 return {x,y,n,m,cp,prefix,global};
}
function positionFeatures(c,t){
 const {x,y,n,m,cp,prefix,global}=c;let o=[],local=[];
 for(let z=0;z<OFFS.length;z++){let off=OFFS[z];for(let radius of [0,2,6,12]){let lo=Math.max(0,t-radius,-off),hi=Math.min(n,t+radius+1,m-off),v=hi>lo?Math.round(100*(prefix[z][hi]-prefix[z][lo])/(hi-lo)):0;o.push(v);if(radius===6)local.push(v);}}
 o.push(...global);let left=0,right=0,prev=0,next=0;
 for(let q=t;q>=0&&q<m&&x[q]===y[q];q--)left++;
 for(let q=t;q<n&&q<m&&x[q]===y[q];q++)right++;
 for(let q=t-1;q>=cp;q--){if(q<m&&x[q]===y[q]){prev=t-q;break;}}
 for(let q=t+1;q<Math.min(n,m);q++){if(x[q]===y[q]){next=q-t;break;}}
 let best=local.indexOf(Math.max(...local)),order=local.slice().sort((a,b)=>b-a),gb=global.indexOf(Math.max(...global));
 o.push(t,Math.min(255,t-cp),n,m,Math.max(0,Math.min(255,m-n+128)),cp,Math.round(100*t/n),left,right,prev,next,best,order[0],order[1],gb,global[gb]);
 for(let lag=1;lag<=8;lag++)o.push(t>=lag?100* +(x[t]===x[t-lag]):0,t>=lag&&t<m?100* +(y[t]===y[t-lag]):0);
 for(let off of [-8,-6,-4,-2,0,2,4,6,8]){
  let lo=Math.max(0,t-12,-off),hi=Math.min(n,t+13,m-off),map=new Int16Array(83).fill(-1),rev=new Int16Array(83).fill(-1),distinct=new Set(),conflict=0;
  for(let q=lo;q<hi;q++){let a=x[q],b=y[q+off];if((map[a]>=0&&map[a]!==b)||(rev[b]>=0&&rev[b]!==a))conflict++;map[a]=b;rev[b]=a;distinct.add(a);}
  o.push(conflict,Math.max(0,hi-lo-distinct.size));
 }
 assert(o.length===featNames().length);return o.map(v=>Math.max(0,Math.min(255,v)));
}
function appendRows(buffers,split,x,y,rep,pair,random,count,flip){
 if(flip)[x,y]=[y,x];let truth=alignment(x.pt,y.pt),ctx=pairContext(x.ct,y.ct),eligible=ids(x.pt.length).filter(t=>t>=ctx.cp&&truth.kind[t]!==5);
 const positions=R.sample(eligible,Math.min(count,eligible.length),random);
 for(let t of positions){
  let z=buffers[split],row=z.rows++;z.x.set(positionFeatures(ctx,t),row*featNames().length);
  z.y.set([truth.kind[t],Math.max(0,Math.min(34,truth.offset[t]+17)),truth.size[t],+(t<y.pt.length&&x.pt[t]!==y.pt[t])],row*4);
  z.meta.set([rep,pair,t,flip?1:0],row*4);
 }
}
function freeze(){
 guard('predeclare fresh validation, simultaneous checks and edit-estimator assessment');
 put('INFERENCE_PROTOCOL.json',{created_utc:new Date().toISOString(),validation_sets_per_selected:4096,selected_families:4,splits:{training:[0,1024],calibration:[1024,2048],test:[2048,4096]},fresh_seed_rule:'SEED+1000000000+rank*9000001+trial*53 source; separate key seed+2000000000+rank*9000001+trial*59. Independent main stream.',positions_per_pair:{training:8,calibration:2,test:2},pair_directions:'Alternate orientation by (trial+pair) parity; all36 pairs; entire nine-message sets assigned to splits.',features:featNames(),canonical_truth:'Unit-cost Levenshtein, diagonal then left-only then right-only tie priority; end on last row/column with minimum cost, then greatest summed endpoint. Only trailing overhangs censored. Kind0 aligned same character;1 substitution;2 left-only;3 right-only insertion immediately before a matched left site;4 mixed;5 terminal unknown (excluded). Offset=right_index-left_index, left-only carries preceding offset. Size is contiguous substitution/left-only block or preceding right insertion; capped17. Minimum-edit descriptions are not proof of historical editorial intent.',primary_joint_score:'Same frozen14-group mean clipped z2; all532 columns; no refit on fresh packets.',simultaneous_veto:'Additionally evaluate maximum per-group standardized distance: each frozen group score has its own fresh calibration rank; Bonferroni14 min-p is a conservative any-group diagnostic. Per-cell rank not a family posterior. Main-cell selection and reused target are explicit.',forest:{trees:20,max_depth:11,min_leaf:60,features_per_node:16,bins:16,max_training_rows:180000,bootstrap_rows_per_tree:100000,seed:202610251453,criterion:'Gini of five canonical edit kinds',outputs:'Leaf counts for edit kind, signed offset bins, edit-size bins, direct same-index plaintext difference; no letters or key state.'},confidence_rule:'Choose smallest calibration edit-confidence threshold in .50,.55,...,.95,.98 with>=100 predicted edit examples and Wilson95 lower precision>=.80. Freeze before test; independent held-out edit precision, recall and size accuracy reported. If no threshold passes, abstain. Separate pointwise90% offset and size credible bands are empirically assessed, not assumed calibrated.',model_warning:'All Eye maps conditional on sampled model. Poor joint predictive fit invalidates confident content identification even when in-model edit estimator is accurate. Cross-family and alternative edit-law stress tests reported. No unknown-key fitting, new gate credit, or semantic word identification.',source_sha256:R.sha(fs.readFileSync(__filename))});
 console.log(JSON.stringify({stage:'inference freeze',features:featNames().length}));
}
function validate(rankArg){
 const rank=+rankArg,selection=get('SELECTION.json').selected[rank-1],cell=R.cells()[selection.cell],n=get('INFERENCE_PROTOCOL.json').validation_sets_per_selected,D=R.schema().names.length;
 guard('fresh validation and known-edit dataset rank'+rank);let b=Buffer.alloc(n*D*4),buffers={},checks=[],start=Date.now(),counts={};
 for(let [split,cap] of Object.entries({training:1024*36*8,calibration:1024*36*2,test:2048*36*2}))buffers[split]={x:new Uint8Array(cap*featNames().length),y:new Uint8Array(cap*4),meta:new Uint16Array(cap*4),rows:0};
 for(let t=0;t<n;t++){
  if(t%32===0)guard();let lang=t%2?'fi':'en',c=R.corpora()[lang],p=R.source(c,cell,A.rng(SEED+1000000000+rank*9000001+t*53)),k=R.key(selection.family,c.alphabet.length,A.rng(SEED+2000000000+rank*9000001+t*59),c),ct=p.plaintext.map(x=>R.encode(k,x)),v=R.features(ct),split=t<1024?'training':t<2048?'calibration':'test',count=split==='training'?8:2;
  for(let j=0;j<D;j++)b.writeFloatLE(v[j],(t*D+j)*4);
  let pair=0;for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
   appendRows(buffers,split,{pt:p.plaintext[i],ct:ct[i]},{pt:p.plaintext[j],ct:ct[j]},t,pair,A.rng(SEED+300000000+rank*1700001+t*61+pair*71),count,(t+pair)%2);pair++;
  }
  if(t<4){ct.forEach((s,i)=>eq(R.decode(k,s),p.plaintext[i]));checks.push({rank,lang,cell,family:selection.family,source:p,key:k,ciphertext:ct,features:v});}
  counts[lang]=(counts[lang]||0)+1;if(t%128===0)console.log(JSON.stringify({rank,completed:t,total:n,elapsed_s:(Date.now()-start)/1000}));
 }
 let manifest=[];function save(name,data){let p=path.join(GEN,name);fs.writeFileSync(p,data,{flag:'wx'});manifest.push({path:path.relative(ROOT,p).replaceAll('\\','/'),bytes:data.length,sha256:R.sha(data)});}
 save('VALIDATION_'+rank+'.f32',b);
 for(let split of Object.keys(buffers)){
  let z=buffers[split],rows=z.rows;
  save('EDIT_'+rank+'_'+split+'_X.u8',Buffer.from(z.x.subarray(0,rows*featNames().length)));save('EDIT_'+rank+'_'+split+'_Y.u8',Buffer.from(z.y.subarray(0,rows*4)));let mb=Buffer.alloc(rows*8);for(let i=0;i<rows*4;i++)mb.writeUInt16LE(z.meta[i],2*i);save('EDIT_'+rank+'_'+split+'_META.u16',mb);
 }
 put('generated/VALIDATION_'+rank+'_CHECKS.json',checks);put('VALIDATION_'+rank+'.json',{status:'COMPLETE',rank,...selection,sets:n,languages:counts,feature_columns:D,edit_feature_columns:featNames().length,edit_rows:Object.fromEntries(Object.entries(buffers).map(([s,z])=>[s,z.rows])),manifest,source_sha256:R.sha(fs.readFileSync(__filename)),elapsed_s:(Date.now()-start)/1000,completed_utc:new Date().toISOString()});console.log(JSON.stringify({rank,status:'COMPLETE',elapsed_s:(Date.now()-start)/1000}));
}
function alignmentControls(){
 guard('canonical alignment and feature controls on public tiny strings');let tests=[['ABCDEF','ABCDEF'],['ABCDEF','ABXDEF'],['ABCDEF','ABQCDEF'],['ABQCDEF','ABCDEF'],['ABCDEF','ABCDEFZZZ'],['ABCDEFZZZ','ABCDEF'],['ABABCD','ABCD']];
 let rows=tests.map(([a,b])=>{let z=alignment([...a],[...b]);return {a,b,...Object.fromEntries(Object.entries(z).map(([k,v])=>[k,ArrayBuffer.isView(v)?[...v]:v]))};});
 assert(rows[0].cost===0&&rows[1].cost===1&&rows[2].cost===1&&rows[3].cost===1&&rows[4].cost===0&&rows[5].cost===0&&rows[6].cost===2);
 let relabels=0;for(let t=0;t<32;t++){
  let r=A.rng(SEED+t),x=ids(98).map(()=>r.below(83)),y=ids(117).map(()=>r.below(83)),perm=R.shuffle(ids(83),r),c=pairContext(x,y),cc=pairContext(x.map(v=>perm[v]),y.map(v=>perm[v]));for(let at of [24,49,75])eq(positionFeatures(c,at),positionFeatures(cc,at));relabels++;
 }
 put('ALIGNMENT_AND_FEATURE_CONTROLS.json',{status:'PASS',tiny_alignments:rows,label_invariance_packets:relabels,feature_columns:featNames().length,created_utc:new Date().toISOString()});console.log(JSON.stringify({status:'PASS',tests:rows.length,relabels}));
}
function stress(rankArg){
 const rank=+rankArg,selected=get('SELECTION.json').selected[rank-1],menu=R.cells().filter(c=>c.genealogy===selected.genealogy&&c.mode!=='none'),count=2,cap=menu.length*64*36*count,D=featNames().length,z={x:new Uint8Array(cap*D),y:new Uint8Array(cap*4),meta:new Uint16Array(cap*4),rows:0};let reps=[],rep=0;
 guard('alternative-edit-law held-out stress rank'+rank);
 for(let cell of menu)for(let t=0;t<64;t++,rep++){
  if(t%16===0)guard();let lang=t%2?'fi':'en',c=R.corpora()[lang],p=R.source(c,cell,A.rng(SEED+3400000000+rank*100003+rep*79)),k=R.key(selected.family,c.alphabet.length,A.rng(SEED+3500000000+rank*100003+rep*83),c),ct=p.plaintext.map(x=>R.encode(k,x)),pair=0;
  for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){appendRows({test:z},'test',{pt:p.plaintext[i],ct:ct[i]},{pt:p.plaintext[j],ct:ct[j]},rep,pair,A.rng(SEED+rep*101+pair*103),count,(rep+pair)%2);pair++;}
  reps.push({rep,cell:cell.id,mode:cell.mode,rate:cell.rate,lang});
 }
 function save(n,b){fs.writeFileSync(path.join(GEN,n),b,{flag:'wx'});}
 save('EDIT_'+rank+'_stress_X.u8',Buffer.from(z.x.subarray(0,z.rows*D)));save('EDIT_'+rank+'_stress_Y.u8',Buffer.from(z.y.subarray(0,z.rows*4)));let b=Buffer.alloc(z.rows*8);for(let i=0;i<z.rows*4;i++)b.writeUInt16LE(z.meta[i],2*i);save('EDIT_'+rank+'_stress_META.u16',b);
 put('STRESS_'+rank+'.json',{status:'COMPLETE',rank,family:selected.family,genealogy:selected.genealogy,rows:z.rows,nine_message_sets:rep,replicates:reps,created_utc:new Date().toISOString()});console.log(JSON.stringify({rank,stress_sets:rep,rows:z.rows}));
}
function eyeFeatures(){
 guard('produce key-free Eye pair feature vectors after validated estimator assessment');assert(get('EDIT_ESTIMATOR_VALIDATION.json').status==='COMPLETE');let raw=fs.readFileSync(path.join(ROOT,'data/derived/messages.json'));eq(R.sha(raw),'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08');let d=JSON.parse(raw).messages,S=R.NAMES.map(n=>d[n].values.slice(1)),rows=[],meta=[],pair=0;
 for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){
  for(let flip of [false,true]){let x=S[flip?j:i],y=S[flip?i:j],ctx=pairContext(x,y);for(let t=ctx.cp;t<x.length;t++){rows.push(...positionFeatures(ctx,t));meta.push({pair,left:R.NAMES[flip?j:i],right:R.NAMES[flip?i:j],t,direction:flip?1:0,prefix:ctx.cp});}}
  pair++;
 }
 fs.writeFileSync(path.join(GEN,'EYE_EDIT_X.u8'),Buffer.from(rows),{flag:'wx'});put('EYE_EDIT_INDEX.json',meta);console.log(JSON.stringify({stage:'Eye key-free features',position_rows:meta.length,columns:featNames().length}));
}
module.exports={alignment,pairContext,positionFeatures,featNames};
if(require.main===module){let [stage,...args]=process.argv.slice(2);({freeze,validate,alignmentControls,eyeFeatures,stress}[stage]||(()=>{throw Error('stage')}))(...args);}
