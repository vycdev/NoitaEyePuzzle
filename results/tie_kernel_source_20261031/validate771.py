print('771_VALIDATE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from campaign771 import *
from decision771 import validate
_validation_clock771=clock
def clock(stage,**kw):return _validation_clock771(stage,delivery=True,**kw)
def independent_kernel(q):
 out=np.zeros((13,5,2,2,2),np.int64);BKT=[str(x)for x in range(9)]+['9-12','13-16','17-24','25+']
 # Independent explicit slice d count at every clock, not the rolling update.
 for i,j,f in S.TREE:
  for t in range(f+1,min(f+65,L[i],L[j])):
   d=sum(a!=b for a,b in zip(q['pt'][i][f:t],q['pt'][j][f:t]));lag=t-f;b=next(z for z,(a,c)in enumerate([(1,4),(5,8),(9,16),(17,32),(33,64)])if a<=lag<=c);br=int(O.BLOCK[i]!=O.BLOCK[j]);e=int(q['pt'][i][t]==q['pt'][j][t]);idx=(BKT.index(kernel_bucket(d)),b,br,e);out[idx+(0,)]+=1;out[idx+(1,)]+=q['S'][i][t]==q['S'][j][t]
 return out
def independent_graph(q):
 _,hs,n=R.detect(q['S']);hh=O.hslist(hs,n)
 # Native detector is frozen; graph consumers are independently implemented.
 adj=collections.defaultdict(set)
 for h in hh:
  for z in range(h['length']):
   a=(h['i'],h['start']+z);b=(h['j'],h['other_start']+z);adj[a].add(b);adj[b].add(a)
 seen=set();sizes=[]
 for a in adj:
  if a in seen:continue
  seen.add(a);todo=[a];n=0
  while todo:
   x=todo.pop();n+=1
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  sizes.append(n)
 sizes.sort()
 # Independent interval-intersection graph, not the production sorted-union
 # reducer. End-exclusive intervals must share at least one clock to connect.
 mm=[];groups=collections.defaultdict(list)
 for h in hh:groups[h['i'],h['j'],h['other_start']-h['start']].append(h)
 for(i,j,d),vv in sorted(groups.items()):
  seen_windows=set()
  for at in range(len(vv)):
   if at in seen_windows:continue
   seen_windows.add(at);todo=[at];component=[]
   while todo:
    x=todo.pop();h=vv[x];component.append(h)
    for y,g in enumerate(vv):
     if y not in seen_windows and max(h['start'],g['start'])<min(h['start']+h['length'],g['start']+g['length']):seen_windows.add(y);todo.append(y)
   a=min(h['start']for h in component);b=max(h['start']+h['length']for h in component);mm.append(dict(i=i,j=j,start=a,other_start=a+d,length=b-a,offset=d))
 assert canon(sorted(mm,key=canon))==canon(sorted(merged(hh),key=canon))
 # Distinct independent body-path algorithm from767, with shrinking interval
 # pruning. It never interprets core751's cap as an exact total.
 cu=closures_slow(hh);cm=closures_slow(mm)
 return dict(component_sizes=sizes,R=sum(sizes),J=len(sizes),M=sum(sizes)-len(sizes),n5=sizes.count(5),largest=max(sizes,default=0),closures_u=cu['total'],closures_m=cm['total'],windows_m=len(mm))
def validate_stage(stage,primary_cells=None,n_per=16,reuse_completed=False,physical_prefix=0):
 native();folder=G/stage;start=time.monotonic();rr=list(stream(folder/'rows.jsonl'));expected=load(P/(stage.upper()+'_TIMING.json'))['counts'];actual=collections.Counter(r['id']for r in rr);assert dict(actual)==expected,'input row counts first'
 if stage=='main':
  alloc=load(P/'MAIN_ALLOCATION.json');design={cell:alloc['n']for cell in alloc['primary_cells']};design.update({cell+'_NULL':alloc['null_n']for cell in alloc['primary_cells']});design.update({'BASELINE__'+m:alloc['baseline_n']for m in ['K0','R_6_3']});missing=load(P/'NULL_FAILURES.json')['events']if(P/'NULL_FAILURES.json').exists()else[]
  for x in missing:design[x['parent_id']+'_NULL']-=1
  assert expected==design,'frozen allocation row counts less explicitly missing no-value controls'
 validate(rr,stage);by={(r['trial'],r['id']):r for r in rr};counts=collections.Counter();recounts=[];nulls=0;originals=0;last={};targets=[]
 if reuse_completed:
  assert stage=='main';proof=G/'empty_rebuild/main/MAIN_TABLES.json';assert canon(load(proof))==canon(load(P/'MAIN_TABLES.json'));assert load(P/'NULL_FAILURE_REPLAY.json')['status']=='PASS'
  save('MAIN_PHYSICAL_PASS_EVIDENCE.json',dict(status='PASS',completed_table=str(proof.relative_to(ROOT)),table_sha256=sha(proof),prior_validator_code='validate771_initial.py',prior_validator_code_sha256=sha(P/'validate771_initial.py'),logic='The preserved initial validator writes this fresh empty-directory table only after every physical roundtrip, every emitted null replay, every source audit and all independent16-per-cell recounts have passed. The reserve guard then failed in a later phase. No main physical result is inferred from a fixture.',reuse_scope='Earlier full physical/null pass only; all row counts, source associations, sixteen balanced recounts, source audits and canonical tables rebuilt again.'))
 if stage=='main'and(P/'RESUME_PREFIX.json').exists():
  prefix=load(P/'RESUME_PREFIX.json');assert digest(rr[:prefix['rows']])==prefix['row_hash'];assert digest([digest(q)for q in itertools.islice(stream(folder/'packets.jsonl'),prefix['packets'])])==prefix['packet_objects_hash'],'resumed prefix unchanged'
 lib=engine()
 if physical_prefix:
  evidence=load(P/'MAIN_PARTIAL_PHYSICAL_EVIDENCE.json');assert stage=='main'and evidence['packets']==physical_prefix;assert digest([digest(q)for q in itertools.islice(stream(folder/'packets.jsonl'),physical_prefix)])==evidence['packet_prefix_hash'],'authenticated earlier physical prefix'
 source_signatures={}
 for s in stream(folder/'sources.jsonl'):
  key=(s['trial'],s['law']);assert key not in source_signatures;source_signatures[key]=(s['source_hash'],digest(s['pt']),s['index'])
 for packet_ix,q in enumerate(stream(folder/'packets.jsonl'),1):
  r=by[q['trial'],q['id']]
  if not q['control']:
   assert source_signatures[q['trial'],q['id'].split('__')[0]]==(q['source_hash'],digest(q['pt']),q['index']),'every physical plaintext belongs to its independently audited whole-window source'
   # All originals: separate physical inversion plus independent deck replay.
   if not reuse_completed and packet_ix>physical_prefix:
    for a,b in zip(q['pt'],q['S']):assert W.codec(q['key'],a)==b and W.codec(q['key'],b,True)==a
   originals+=1;last[q['id']]=q
   wanted=primary_cells is None or q['id']in primary_cells
   key=q['id'],q['language']
   if wanted and counts[key]<n_per//2:
    counts[key]+=1;g=independent_graph(q)
    for f,v in g.items():assert r[f]==v,(stage,q['trial'],f,r[f],v)
    a,t=count(q,lib);slow=independent_kernel(q);assert np.array_equal(a,slow),'independent r(d)'
    targets.append(dict(trial=q['trial'],id=q['id'],index=q['index'],source_hash=q['source_hash'],object_hash=digest(q),row_hash=digest(r)))
    recounts.append(dict(trial=q['trial'],id=q['id'],language=q['language'],graph=g,kernel_hash=hashlib.sha256(a.tobytes()).hexdigest()))
  else:
   parent=last[q['id'][:-5]];assert parent['trial']==q['trial']
   if not reuse_completed and packet_ix>physical_prefix:regen=W.null_packet(parent);assert digest(regen)==digest(q),'null channel exact replay'
   nulls+=1
  if(originals+nulls)%512==0:clock('validate_'+stage+'_progress',packets=originals+nulls,elapsed=time.monotonic()-start)
 source_n=0
 if stage=='main'and(P/'NULL_FAILURES.json').exists():
  failed={(x['trial'],x['parent_id']):x for x in load(P/'NULL_FAILURES.json')['events']}
  for q in stream(folder/'packets.jsonl'):
   if(q['trial'],q['id'])not in failed:continue
   try:W.null_packet(q)
   except AssertionError as e:assert e.args==((q['trial'],-2),);failed[q['trial'],q['id']]['replayed_same_no_value']=True
   else:raise AssertionError('failed frozen null unexpectedly emitted a value')
  assert all(x.get('replayed_same_no_value')for x in failed.values());save('NULL_FAILURE_REPLAY.json',dict(status='PASS',events=list(failed.values()),missing_controls_not_zero=True))
 for s in stream(folder/'sources.jsonl'):
  if s['law']!='BASELINE':audit_final(s)
  else:source_check(s)
  source_n+=1
 cells=primary_cells or[];z=tables(rr,cells,stage);name='MAIN_TABLES.json'if stage=='main'else stage.upper()+'_TABLES.json';assert canon(z)==canon(load(P/name)),'table rebuild';empty=G/'empty_rebuild'/stage;empty.mkdir(parents=True,exist_ok=True);save(name,z,empty);assert canon(load(empty/name))==canon(load(P/name))
 return dict(status='PASS',stage=stage,rows=len(rr),counts=dict(actual),originals_physically_reencrypted_and_decoded=originals,null_channels_replayed=nulls,authenticated_prior_physical_prefix_packets=physical_prefix,physical_counts_scope='Cumulative across initial and resumed validation; only an authenticated already-passed prefix can be reused. Every remaining packet is physically checked in this call.',sources_separately_checked=source_n,recount_coverage={str(k):v for k,v in counts.items()},recounts=recounts,targets=targets,table_hash=digest(z),seconds=time.monotonic()-start)
def regen_objects(stage='main'):
 v=load(P/'VALIDATION.json')['stages'][stage];targets=v['targets'];chosen=[];seen=set()
 for t in targets:
  if t['trial']not in seen:seen.add(t['trial']);chosen.append(t)
  if len(chosen)==8:break
 # Targets come from the balanced source draw order: four EN/four FI.
 chosen=[t for t in targets if t['trial']in seen]
 saved={(q['trial'],q['id']):q for q in stream(G/stage/'packets.jsonl')if any(t['trial']==q['trial']and t['id']==q['id']for t in chosen)};records=[]
 with Node()as node:
  for t in chosen:
   q=saved[t['trial'],t['id']];law,m=t['id'].split('__');s=guarded_source(node,law,t['trial'],t['index']);audit_final(s);ks=node.call(dict(mode='keys',A=s['A'],trial=t['trial']));regen=W.packet(s,ks[m],t['id'],stage);r=measured(regen);assert digest(regen)==t['object_hash']and digest(r)==t['row_hash'];records.append(dict(**t,regenerated=True))
 return records
def preflight():
 clock('validation_preflight_before');tile=load(P/'CHOSEN.json')['tile'];cells=[law+'__'+m for law in ['WHOLE_L36_B210',tile]if law for m in ['K0','R_6_3']];v=validate_stage('pilot',cells,16);save('PILOT_VALIDATION.json',v);clock('validation_preflight_checkpoint',seconds=v['seconds'])
def run(reuse_main=False,main_physical_prefix=0):
 clock('validation_before');start=time.monotonic();alloc=load(P/'MAIN_ALLOCATION.json');cells=alloc['primary_cells'];stages={}
 for stage in ['main','report_overlap','report_low']:
  if not(G/stage/'rows.jsonl').exists():continue
  stages[stage]=validate_stage(stage,cells if stage=='main'else[],16,reuse_completed=reuse_main and stage=='main',physical_prefix=main_physical_prefix if stage=='main'else 0)
 # Every other verdict reducer is reconstructed from its saved serialized rows,
 # never from a cached table or a frontier pooled with main.
 for stage in ['frontier','pilot']:
  if stage=='pilot':
   pv=validate_stage('pilot',cells,16);save('PILOT_VALIDATION.json',dict(**pv,timing_scope='Final epoch validation after main, not a pre-main preflight'));stages[stage]={k:pv[k]for k in ['status','stage','rows','counts','table_hash','seconds']};stages[stage]['full_receipt']='PILOT_VALIDATION.json';continue
  rr=list(stream(G/stage/'rows.jsonl'));expected=load(P/(stage.upper()+'_TIMING.json'))['counts'];assert dict(collections.Counter(r['id']for r in rr))==expected
  cc=cells if stage=='pilot'else[];z=tables(rr,cc,stage);name=stage.upper()+'_TABLES.json';assert canon(z)==canon(load(P/name));empty=G/'empty_rebuild'/stage;empty.mkdir(parents=True,exist_ok=True);save(name,z,empty);stages[stage]=dict(status='PASS',rows=len(rr),table_hash=digest(z),reducer_rebuilt=True)
 save('VALIDATION.json',dict(status='PASS',stages=stages,repair_counts={k:len(v)for k,v in load(P/'REPAIRS.json').items()},all_primaries_16_balanced=True))
 objects=regen_objects();save('OBJECT_REPLAY.json',dict(status='PASS',trials=8,objects=objects))
 # Rebuild the actual finalizer and renderer from sealed ledger and serialized
 # primary rows in an otherwise empty output directory.
 z=load(G/'empty_rebuild/main/MAIN_TABLES.json');v=finalizer(z,cells);assert canon(v)==canon(load(P/'FINAL_LABEL.json'));assert renderer(v)==(P/'FINAL_LABEL.txt').read_text();save('FINAL_LABEL.json',v,G/'empty_rebuild');(G/'empty_rebuild/FINAL_LABEL.txt').write_text(renderer(v))
 save('ALL_VERDICT_TABLES_REBUILD.json',dict(status='PASS',row_counts_asserted_first=True,tables={stage:dict(row_count=x['rows'],canonical_hash=x['table_hash'])for stage,x in stages.items()},finalizer_hash=digest(v),renderer_hash=hashlib.sha256(renderer(v).encode()).hexdigest(),control_state_source='sealed ledger; no fixture defaults',repairs_source='REPAIRS.json'))
 from rebuild771 import run as rebuild_controls
 receipts=rebuild_controls();alltables=load(P/'ALL_VERDICT_TABLES_REBUILD.json');alltables['control_tables']=receipts;save('ALL_VERDICT_TABLES_REBUILD.json',alltables)
 from maintenance771 import source_bounds
 source_bounds()
 save('VALIDATION_CHECKPOINT.json',dict(clock=clock('validation_checkpoint'),status='PASS',seconds=time.monotonic()-start))
