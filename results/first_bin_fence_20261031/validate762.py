"""Physical validation and deterministic regeneration, using separate 759 routine."""
from base762 import *
import study762 as W762
import decision762 as V
import fence762 as F
import reports762 as H
def validate():
 clock('validation_start');R.native();totals={};bfs=[];origins={};saved_sources={};saved_packets={};candidates=set(range(762200000,762200008));repairs=read(D/'REPAIRS.json');controls=read(D/'CONTROL_CHECKLIST.json')['controls']
 for stage in ['pilot','main']:
  folder=G/stage
  if not (folder/'rows.jsonl').exists():continue
  expected={(r['trial'],r['id']):r for r in rows(folder/'rows.jsonl')};seen=set();norig=nnull=chars=nsources=0;current={};tie_c=collections.defaultdict(lambda:np.zeros((5,3,2),dtype=np.int64));tie_n=collections.Counter();extra=collections.defaultdict(lambda:np.zeros(5,dtype=np.int64));low_audit={}
  for s in rows(folder/'sources.jsonl'):
   F.separate_check(s['pt'],F.plan(s['w'],s['mode']),s['mode']);S.hard_check(s['pt'],F.plan(s['w'],s['mode']));nsources+=1
   if stage=='main' and s['trial'] in candidates:saved_sources[s['trial'],s['w'],s['mode']]=s
  for q in rows(folder/'packets.jsonl'):
   key=q['trial'],q['id'];assert key not in seen;seen.add(key);r=expected[key]
   # All scalars replay through unmodified 759, including every algebra input.
   assert canon(W762.measured(q))==canon(r),key
   if not q['control']:
    for pt,ct in zip(q['pt'],q['S']):chars+=Q759.independent_physical(q['key'],pt,ct)
    norig+=1;current[q['id']]=q
    if stage=='main' and q['id'] in ['K0_F4_w2','R_6_3_F4_w2']:
     z=H.tie_origins([q]);tie_n[q['id']]+=1
     for b,d in enumerate(z['arms'][q['id']]):
      for j,typ in enumerate(['imposed_sites','other_imposed','natural']):tie_c[q['id']][b,j]+=np.array([d[typ]['plaintext_ties'],d[typ]['ciphertext_returns']])
     for i,j,f in S.TREE:
      for lag in range(1,65):
       t=f+lag
       if t<min(L[i],L[j]) and q['S'][i][t]==q['S'][j][t] and q['pt'][i][t]!=q['pt'][j][t]:extra[q['id']][0 if lag<=4 else 1 if lag<=8 else 2 if lag<=16 else 3 if lag<=32 else 4]+=1
   else:
    parent=current[q['id'][:-5]];assert parent['packet_hash']==q['parent_hash'];assert canon(W762.null_packet(parent))==canon(q);nnull+=1
   if stage=='main' and q['trial']<762200016 and q['id'] in ['K0_F4_w2','R_6_3_F4_w2']:
    slow=Q759.bfs_recount(q);ev,opp=Q759.distinct_slow(q['S']);assert all(r[f]==v for f,v in slow.items());assert ev==r['event_bins'] and opp==[50,62,148,514,1152];bfs.append(dict(trial=q['trial'],id=q['id'],R=r['R'],J=r['J'],M=r['M'],events=ev))
   if stage=='main' and q['trial'] in candidates:saved_packets[key]=q
   if (norig+nnull)%256==0:clock('validation_'+stage+'_progress',packets=norig+nnull,originals=norig,nulls=nnull)
  assert seen==set(expected);V.validate(list(expected.values()),stage)
  totals[stage]=dict(originals=norig,nulls=nnull,characters=chars,sources=nsources,all_measurements_replayed=True)
  if stage=='main':
   for arm,a in tie_c.items():
    out=[]
    for b in range(5):
     out.append({typ:dict(plaintext_ties=int(a[b,j,0]),ciphertext_returns=int(a[b,j,1]),return_rate=float(a[b,j,1]/a[b,j,0]) if a[b,j,0] else None,exact95=list(interval(int(a[b,j,1]),int(a[b,j,0])))) for j,typ in enumerate(['imposed_sites','other_imposed','natural'])})
    origins[arm]=dict(n=tie_n[arm],bins=out,unequal_plaintext_ciphertext_returns=extra[arm].tolist())
   save('TIE_ORIGINS.json',dict(status='DESCRIPTIVE',arms=origins,pooled_rates='opportunity-wise exact95; sources induce dependence, these are descriptive not inferential family tests',classes='direct83 sites;other imposed closure;natural plaintext equality;unequal-plaintext ciphertext coincidences separate'))
  clock('validation_'+stage+'_physical_complete',**totals[stage])
 save('PHYSICAL_AND_BFS.json',dict(all_pass=True,totals=totals,slow_BFS_events=bfs,balanced_blocks_per_primary_cell=16))
 if 'main' in totals:
  keys=W762.make_keys('replay',8,762200000);origkeys={q['trial']:q for q in rows(G/'main/keys.jsonl') if q['trial'] in candidates};assert canon(keys)==canon(origkeys);replayed=[]
  for (t,w,mode),old in saved_sources.items():
   new=F.generate(t,old['index'],w,mode);assert canon(new)==canon(old)
   for (tt,arm),q in list(saved_packets.items()):
    if tt!=t or q['w']!=w or q['mode']!=mode or q['control']:continue
    k=W762.get_low(q['index']) if q['machine']=='K0_LOW' else keys[t]['keys'][q['machine']];z=W762.packet(new,k,arm,'main');assert canon(z)==canon(q)
    if (t,arm+'_NULL') in saved_packets:assert canon(W762.null_packet(z))==canon(saved_packets[t,arm+'_NULL'])
    replayed.append(dict(trial=t,id=arm,hash=digest(z)))
  save('SEED_REPLAY.json',dict(trials=8,balanced_EN_FI=[4,4],objects=replayed,all_pass=True))
 clock('validation_seed_replay_complete')
 # Actual completion/repair state is derived from serialized cohort and logs.
 s=state();s.update(logic_repairs=repairs['logic_repairs'],no_value_repairs=repairs['no_value_repairs'],formatting_repairs=repairs['formatting_repairs'],controls_done=all(x['status']=='DONE' and (D/x['receipt']).exists() for x in controls))
 if 'main' in totals:
  a=read(D/'MAIN_ALLOCATION.json');rr=list(rows(G/'main/rows.jsonl'));count=collections.Counter(r['id'] for r in rr);expected={'K0_F4_w2':a['n'],'R_6_3_F4_w2':a['n'],'K0_F4_w2_NULL':a['null_n'],'R_6_3_F4_w2_NULL':a['null_n']}
  if a['report_n']:
   for arm in ['K0_F4_w1','K0_F4_w3','R_6_3_F4_w3']:expected[arm]=a['report_n']
  if a['low_n']:expected['K0_LOW_F4_w2']=a['low_n']
  if a['low_unfenced_n']:expected['K0_LOW_w2']=a['low_unfenced_n']
  s['complete']=dict(count)==expected and a['n']>=2560
  for arm,n in expected.items():
   sub=[r for r in rr if r['id']==arm];assert {r['trial'] for r in sub}==set(range(762200000,762200000+n));assert collections.Counter(r['language'] for r in sub)=={'en':n//2,'fi':n//2}
 else:s['complete']=True
 seal(s)
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);rebuilt=[]
 for stage in totals:
  rr=list(rows(G/stage/'rows.jsonl'));(empty/(stage+'_rows.json')).write_text(canon(rr));z=V.tables(read(empty/(stage+'_rows.json')));assert canon(z)==canon(read(D/(stage.upper()+'_TABLES.json')));(empty/(stage+'_tables.json')).write_text(canon(z));rebuilt.append(dict(stage=stage,table_hash=digest(z)))
  label=V.finalizer(z) if stage=='main' else 'PILOT_DESCRIPTIVE';assert V.renderer(z,label)==(D/(stage.upper()+'_TABLES.md')).read_text()
  if stage=='main':save('FINAL_LABEL.json',dict(label=label));save('FINAL_CONTROL_AUDIT.json',dict(state=s,expected=expected,actual=dict(count),actual_cohort_complete=s['complete'],ledger_sha256=sha(D/'CONTROL_LEDGER.json'),control_receipt_hashes={x['receipt']:sha(D/x['receipt']) for x in controls},label=label))
 if 'main' in totals:
  rebuilt_origin=H.tie_origins(q for q in rows(G/'main/packets.jsonl') if not q['control'] and q['id'] in ['K0_F4_w2','R_6_3_F4_w2'])
  for arm,v in origins.items():assert canon(rebuilt_origin['arms'][arm])==canon(v['bins'])
  (empty/'tie_origins.json').write_text(canon(rebuilt_origin))
 old=read(D/'SAVED759_DISCORDANCES.json');new=H.stage1();assert canon(old)==canon(new);(empty/'saved759.json').write_text(canon(new))
 freeze=read(D/'SCIENCE_FREEZE.json');pins={n:sha(D/n)==h for n,h in freeze['code'].items()};assert all(pins.values()),pins
 inherited=read(D/'INHERITED_PINS.json');assert all(sha(OLD/n)==h for n,h in inherited['code'].items());assert all(sha(OLD/'generated'/n)==h for n,h in inherited['binaries'].items())
 save('EMPTY_REBUILD.json',dict(tables=rebuilt,saved759_identical=True,renderers_identical=True,canonical_JSON_identical=True,science_pins_unchanged=pins,inherited_pins_unchanged=True))
 clock('validation_complete')
