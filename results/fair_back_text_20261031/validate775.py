"""Independent physical/source observers and canonical empty rebuilds."""
from base775 import *
sys.path.append(str(P772))
import reduce775 as V,validate772 as Q
from stages775 import audit_global_separate,keys775,load_rows
def added_equalities_direct(s):
 flat=sum(s['pt'],[])
 # Independently enumerate committed merged windows and raw coordinates. Never
 # call production additions() or its plan to decide which lead-in was spared.
 for i,j,d,start,end in WINDOWS:
  if i==7 and j==8 and d==-2 and start==67 and end==102:continue
  for t in range(start-s['back'],start):assert flat[OFF[i]+t]==flat[OFF[j]+t+d]
def independent_cycles(windows):
 adj=collections.defaultdict(list)
 for k,(i,j,d,s,e)in enumerate(windows):adj[i].append((j,d,s,e,2*k));adj[j].append((i,-d,s+d,e+d,2*k+1))
 seen=set()
 for root in range(9):
  todo=[(root,(root,),(),0,-10000,10000)]
  while todo:
   at,bodies,codes,offset,lo,hi=todo.pop()
   for b,dd,s,e,code in adj[at]:
    if codes and code==codes[-1]^1:continue
    x,y=max(lo,s-offset),min(hi,e-offset)
    if x>=y:continue
    seq=codes+(code,)
    if b==root and len(seq)<=8 and offset+dd==0:seen.add(min(seq,tuple(c^1 for c in reversed(seq))))
    elif b>root and b not in bodies and len(seq)<8:todo.append((b,bodies+(b,),seq,offset+dd,x,y))
 return len(seen)
def merged_bfs(q):
 _,hs,n=R.detect(q['S']);todo=set(range(n));wins=[]
 while todo:
  root=min(todo);todo.remove(root);component={root};stack=[root]
  while stack:
   h=hs[stack.pop()]
   for z in list(todo):
    k=hs[z]
    if(h.i,h.j,h.d)==(k.i,k.j,k.d)and max(h.s,k.s)<=min(h.t,k.t):todo.remove(z);component.add(z);stack.append(z)
  h=hs[root];wins.append((h.i,h.j,h.d,min(hs[z].s for z in component),max(hs[z].t for z in component)))
 return dict(M=len(wins),merged_windows=len(wins),X=n-len(wins),closures_m=independent_cycles(wins))
def part(slot):
 clock('validation_part_before',slot=slot);native();totals={};observers=[];candidates=[]
 for stage in ['pilot','main','report']:
  folder=G/stage/('part'+str(slot))
  if not(folder/'rows.jsonl').exists():continue
  rr=list(rows(folder/'rows.jsonl'));expected={(r['trial'],r['id']):r for r in rr};assert len(expected)==len(rr);V.validate(rr,stage)
  if stage!='report':
   dropped=list(rows(folder/'dropped.jsonl'));kept={r['trial']for r in rr};assert all(x['trial']not in kept for x in dropped)
   for x in dropped:
    for failure in x['failures']:
     s=source(x['trial'],x['index'],failure['arm']);assert s['source_hash']==failure['source_hash'];assert audit_global_separate(s['pt'])
  sf=G/('main'if stage=='report'else stage)/('part'+str(slot))/'sources.jsonl';ns=0;source_map={}
  for s in rows(sf):
   assert s['source_hash']==digest(s['pt']);assert s['book']==S.book_for(s['index'])['book']and s['language']==('en'if s['index']%2==0 else'fi')
   source_map[s['trial'],s['source_tag']]=s['source_hash']
   if stage!='report':
    OLD.separate_source(s);assert not audit_global_separate(s['pt']);assert not global_no24(s['pt'])
    if s['back']:added_equalities_direct(s)
    ns+=1
  seen=set();parents={};orig=null=chars=0;balanced=collections.Counter()
  for q in rows(folder/'packets.jsonl'):
   k=q['trial'],q['id'];assert k in expected and k not in seen;seen.add(k);r=expected[k];assert r['packet_hash']==q['packet_hash']
   if not q['control']:
    assert digest(q['pt'])==q['source_hash']==source_map[q['trial'],q['source_tag']]
    for pt,ct in zip(q['pt'],q['S']):chars+=ODD.independent(q['key'],pt,ct)if q['key'].get('kind')=='ODD_ORBIT'else B.Q759.independent_physical(q['key'],pt,ct)
    parents[q['id']]=q;orig+=1
   else:
    parent=parents[q['id'][:-5]];assert q['parent_hash']==parent['packet_hash'];nq=null_packet(parent);nq['ordinal']=parent['ordinal'];assert canon(nq)==canon(q);null+=1
   if stage=='main'and q['id']in PRIMARY and balanced[q['id']]<8:
    balanced[q['id']]+=1;slow=Q.bfs(q);slow['graph_M']=slow.pop('M');slow.update(merged_bfs(q));assert all(canon(r[f])==canon(v)for f,v in slow.items());assert r['n5']==r['class_histogram'].get('5',0)
    observers.append(dict(trial=q['trial'],id=q['id'],language=q['language'],**slow))
   if stage=='main'and q['id']=='R63_BX'and len(candidates)<4:candidates.append((q['trial'],q['index']))
   if len(seen)%512==0:clock('validation_progress',slot=slot,cohort=stage,packets=len(seen),originals=orig,nulls=null)
  assert seen==set(expected);totals[stage]=dict(rows=len(rr),originals=orig,nulls=null,characters=chars,sources=ns);clock('validation_physical_complete',slot=slot,cohort=stage,**totals[stage])
 assert len(observers)==8*len(PRIMARY)
 # Eight balanced trials across the two workers, regenerated from the frozen
 # constructors and source sampler, not from a saved key cache.
 kk=keys775([dict(trial=t,index=i,A=len(S.book_for(i)['alphabet']))for t,i in candidates],G/('replay'+str(slot))/'keys');ts={t for t,i in candidates};ss={(s['trial'],s['source_tag']):s for s in rows(G/'main'/('part'+str(slot))/'sources.jsonl')if s['trial']in ts};qq={(q['trial'],q['id']):q for q in rows(G/'main'/('part'+str(slot))/'packets.jsonl')if q['trial']in ts};replay=[]
 reportpath=G/'report'/('part'+str(slot))/'packets.jsonl'
 if reportpath.exists():qq.update({(q['trial'],q['id']):q for q in rows(reportpath)if q['trial']in ts})
 for t,i in candidates:
  cache={};parent=None
  for arm in SPECS:
   if(t,arm)not in qq:continue
   _,w,d,sh,mode=SPECS[arm];tag=canon([w,d,sh,mode])
   if tag not in cache:cache[tag]=source(t,i,arm);assert digest(cache[tag])==digest(ss[t,tag])
   q=packet(cache[tag],key(arm,kk[t]['keys'],t),arm,qq[t,arm]['stage']);q['ordinal']=qq[t,arm]['ordinal'];assert digest(q)==digest(qq[t,arm]);replay.append(dict(trial=t,id=arm,object_hash=digest(q)))
   if arm=='R63_BX':parent=q
  nq=null_packet(parent);nq['ordinal']=parent['ordinal'];assert digest(nq)==digest(qq[t,'R63_BX_NULL'])
 save('VALIDATION_PART'+str(slot)+'.json',dict(all_pass=True,totals=totals,balanced_observers=observers,replay=replay,regenerated_trials=candidates));checkpoint('validation_part'+str(slot));return dict(all_pass=True,totals=totals)
def rebuild():
 clock('validation_rebuild_before');empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);receipts=[]
 for stage in ['pilot','main','report']:
  path=D/(stage.upper()+'_TABLES.json')
  if not path.exists():continue
  rr=load_rows(stage);saved=read(path);allocation=read(D/'MAIN_ALLOCATION.json')
  if stage=='pilot':expected=dict(R63_BX=256,K0_W1=256,K0_F1=256,R63_BX_NULL=64,R63_W2=256,K0_BX=256)
  elif stage=='main':expected=dict(R63_BX=allocation['n'],K0_W1=allocation['n'],K0_F1=allocation['n'],R63_BX_NULL=allocation['null_n'],R63_W2=allocation['small_n'],K0_BX=allocation['small_n'])
  else:expected=dict(R63_W1_BX=allocation['report_n'],TWIN41_BX=allocation['report_n'])
  assert dict(collections.Counter(r['id']for r in rr))==expected==saved['row_counts']
  if stage=='main':
   admitted={a['trial']for k in range(2)for a in read(G/'main'/('part'+str(k))/'ADMITTED.json')};assert len(admitted)==read(D/'MAIN_ALLOCATION.json')['n']
   dropped=[r for k in range(2)for r in rows(G/'main'/('part'+str(k))/'dropped.jsonl')];n=len(admitted);rebuilt_counts=dict(expected=expected,actual=dict(collections.Counter(r['id']for r in rr)),attempted=n+len(dropped),admitted=n,dropped=len(dropped),drop_rate=len(dropped)/(n+len(dropped)),all_cells_dropped_together=True);assert canon(rebuilt_counts)==canon(read(D/'COHORT_COUNTS.json'))
  else:admitted=None
  import audit775 as A
  roster=A.roster(rr,stage);save(stage+'_roster.json',roster,empty)
  z=V.tables(rr,stage,expected,admitted);assert canon(z)==canon(saved);save(stage+'.json',z,empty);label=V.finalizer(z['decision'])if stage=='main'else'PILOT_DESCRIPTIVE'if stage=='pilot'else'REPORT_ONLY';assert V.renderer(z,label)==(D/(stage.upper()+'_TABLES.md')).read_text();receipts.append(dict(stage=stage,rows=len(rr),counts=expected,canonical_hash=digest(z),renderer_hash=digest(V.renderer(z,label))))
 from pre775 import seal_at,ledger
 fdir=empty/'ledger';fdir.mkdir();states={'FAILED_CONTROL':{'failed_control':True},'INCOMPLETE':{'complete':False},'NO_SOURCE':{'source_failed':True},'INSTRUMENT_WEAK':{'instrument':False},'UNPOWERED':{'powered':False}};fixtures=[]
 for f in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
  label=f['label'];rr=read(G/'control'/(label+'.json'));assert len(rr)==f['rows'];z=V.tables(rr,'fixture');assert digest(z)==f['table_hash'];seal_at(ledger(**states.get(label,{})),fdir);actual=V.finalizer(z['decision'],fdir);assert actual==label;assert digest(V.renderer(z,label))==f['render_hash'];fixtures.append(label)
 rr=load_rows('pilot');av,bv=V.join(rr,'K0_W1','R63_W2');inst=dict(K0_W1_RUN5_over_R63_W2=paired([r['RUN5']for r in av],[r['RUN5']for r in bv]),R63_W2_bin1_over_K0_W1=paired([r['gates']['bin1']for r in bv],[r['gates']['bin1']for r in av]));inst['passed']=all(v['p_R']<.01 for v in inst.values());inst['no_other_gate']=True;assert canon(inst)==canon(read(D/'INSTRUMENT.json'))
 save('EMPTY_REBUILD.json',dict(all_pass=True,tables=receipts,all_labels=fixtures,instrument_rebuilt=True,cohort_counts_rebuilt=True,counts_asserted_before_reduction=True))
 pins=read(D/'SCIENCE_FREEZE.json')['code'];diff={n:sha(D/n)for n,h in pins.items()if sha(D/n)!=h};fixes=read(D/'NO_VALUE_FIXES.json')if(D/'NO_VALUE_FIXES.json').exists()else[];allowed={v['name']:v['after_sha256']for fix in fixes for v in fix['files']};assert diff==allowed,(diff,allowed)
 reference=read(D/'PINS.json');assert all(sha(pathlib.Path(p))==h for p,h in reference['code'].items());assert all(sha(G/n)==h for n,h in reference['libraries'].items())
 save('FROZEN_CODE_AUDIT.json',dict(all_unchanged=not bool(diff),only_authorized_no_value_changes=True,authorized_changes=diff,code=pins,reference_pins=reference['code'],reference_libraries=reference['libraries']));checkpoint('validation_rebuild');return dict(all_pass=True)
def finish():
 clock('validation_finish_before');parts=[read(D/('VALIDATION_PART'+str(k)+'.json'))for k in range(2)];assert all(v['all_pass']for v in parts)and read(D/'EMPTY_REBUILD.json')['all_pass']and read(D/'POWER_REBUILD.json')['all_pass'];st=state();rep=read(D/'REPAIRS.json');assert all(st[k]==rep[k]for k in ['logic_repairs','no_value_repairs','formatting_repairs'])
 save('VALIDATION.json',dict(passed=True,parts=['VALIDATION_PART0.json','VALIDATION_PART1.json'],all_originals_physical=True,all_nulls_channel_replayed=True,all_sources_separate_added_equalities_and_global_no24=True,independent_balanced_blocks=96,regenerated_balanced_trials=8,empty_rebuild=True,repairs=rep,startup_stalls=list(rows(D/'STARTUP_STALLS.jsonl'))if(D/'STARTUP_STALLS.jsonl').exists()else[],clock=clock('validation_complete')));checkpoint('validation');return dict(passed=True)
def power_rebuild():
 clock('validation_power_rebuild_before');import power775 as P
 before=read(D/'POWER.json');ledger_before=state();a=read(D/'MAIN_ALLOCATION.json');P.run(a['n'],a['small_n']);assert canon(before)==canon(read(D/'POWER.json'));assert canon(ledger_before)==canon(state())
 save('POWER_REBUILD.json',dict(all_pass=True,canonical_hash=digest(before),state_identical=True,through_actual_finalizer=True,all_boundaries_replayed=True));checkpoint('validation_power_rebuild');return dict(all_pass=True)
