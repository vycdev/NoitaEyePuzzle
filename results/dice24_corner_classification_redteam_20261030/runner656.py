#!/Users/vycdev/eyeloop/venv/bin/python
"""Controlled continuation; injected stop probes exercise this same entrypoint."""
import json, os, pathlib, subprocess, sys, time, collections, itertools
import rebuild656 as m
import oracle656 as oracle
P=m.P;G=m.G

def preflight(control_ok,remaining):
 if not m.gate(control_ok,1200,remaining):
  print(json.dumps({'status':'STOP','control_ok':control_ok,'remaining':remaining,'cohort_read':False}),flush=True)
  return False
 return True

def entry_probes():
 receipts={}
 for name in ('control','budget'):
  marker=G/('entry_read_'+name);assert not marker.exists()
  env=os.environ.copy();env['STEP656_READ_MARKER']=str(marker)
  p=subprocess.run([sys.executable,'-B',str(P/'runner656.py'),'--inject-'+name],capture_output=True,text=True,env=env,check=True)
  outcome=json.loads(p.stdout);assert outcome['status']=='STOP' and not outcome['cohort_read'] and not marker.exists();receipts[name]=outcome
 return receipts

def writer_controls():
 rows=[]
 for t in range(128):
  j=t%4>=2;r=t%2==1
  for arm in m.ARMS:
   J=(not j) if arm.endswith('_NULL') else j;R=(not r) if arm.endswith('_NULL') else r
   rows.append(dict(trial=t,id=arm,language='en' if t<64 else 'fi',book='fixture',floors=[J,True,True,True,True],region='inside' if R else 'low',early=R,late=R,J5=J,R=R,C5=J and R,J6=J,C6=J and R,offset=True))
 path=G/'controlled_writer';m.dump(G/'controlled_writer_input.json',rows);z=m.writer(json.loads((G/'controlled_writer_input.json').read_text()),path,False)
 for arm in m.ARMS:
  a=z['groups'][arm+'/pooled'];assert (a['J5'],a['R'],a['C5'])==(64,64,32)
  assert a['C5_per_J5']=={'numerator':32,'denominator':64,'rate':.5} and a['C5_per_R']=={'numerator':32,'denominator':64,'rate':.5}
  assert a['overlapping_failures_within_J5']==[32,32,32]
 for pair in ('DICE24/DICE24_NULL','K0/K0_NULL'):
  p=z['transitions'][pair+'/pooled'];assert p['J5']=={'00':0,'01':64,'10':64,'11':0};assert p['R']=={'00':0,'01':64,'10':64,'11':0};assert p['C5']=={'00':64,'01':32,'10':32,'11':0}
 # Asymmetry exercises both directions through the actual JSON writer.
 for t in range(16):
  for x in rows:
   if x['trial']==t and x['id']=='DICE24_NULL':x.update(region='low',early=False,late=False,R=False,C5=False,C6=False)
 zz=m.writer(rows,G/'controlled_asym',False);tr=zz['transitions']['DICE24/DICE24_NULL/pooled']['C5'];assert tr=={'00':68,'01':28,'10':32,'11':0}
 swap=[dict(x,id={'DICE24':'DICE24_NULL','DICE24_NULL':'DICE24'}.get(x['id'],x['id'])) for x in rows];inv=m.writer(swap,G/'controlled_swapped',False)['transitions']['DICE24/DICE24_NULL/pooled']['C5'];assert all(tr[k]==inv[k[::-1]] for k in ('00','01','10','11'))
 # Missing, duplicate, empty and null FAIL go through the real writer.
 for bad in (rows[:-1],rows+[rows[0]]):
  try:m.writer(bad,G/'controlled_invalid',False)
  except AssertionError:pass
  else:raise AssertionError('invalid identities accepted')
 assert m.writer([],G/'controlled_empty',False)['groups']['K0/en']['C5_per_R']['rate'] is None
 fail=[dict(x) for x in rows];fail[1]['FAIL']=True;assert m.writer(fail,G/'controlled_fail',False)['groups']['DICE24_NULL/pooled']['FAIL']==1
 return {'shape':'128 blocks, 4 arms, serialized','marginals_per_arm':{'J':64,'R':64,'C':32},'C_transitions':tr,'role_swap':'PASS','empty_missing_duplicate_null_FAIL':'PASS','overlapping_failure_counts':[32,32,32]}

def identity(q,ids):
 expected=set()
 for lang in ('en','fi'):
  expected.update([t for t in range(616100000,616101000) if (t%9<3)==(lang=='en')][:64])
 assert set(ids)==expected
 lengths=[98,102,117,101,136,123,118,119,113];d={(r['trial'],r['id']):r for r in q}
 for t in ids:
  for arm in m.ARMS:
   x=d[t,arm];assert x['stage']=='main' and x['language']==('en' if t%9<3 else 'fi') and x['book']['language']==x['language'] and [len(s) for s in x['S']]==lengths and x['control']==arm.endswith('_NULL')
  assert d[t,'DICE24']['pt']==d[t,'K0']['pt'] and d[t,'DICE24']['source_hash']==d[t,'K0']['source_hash']
 return {'trials':'exact frozen first 64 per language','lengths':lengths,'roles':'checked','source_pairing':'checked'}

def archive_compare(rows,q,tables):
 archived=json.loads((m.ROOT/'results/dice24_five_six_floor_fresh_20261030/ROWS.json').read_text());old={(x['trial'],x['id']):x for x in archived};raw={(x['trial'],x['id']):x for x in q};diff=[]
 def cmp(r,field,a,b):
  if a!=b:diff.append(dict(trial=r['trial'],id=r['id'],field=field,ours=a,archived=b))
 names=['passages','extras','closures','noncommuting','triangle_agreements'];fields=('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets','S2','J5','J6','C5','C6')
 for r in rows:
  a=old[r['trial'],r['id']];packet=raw[r['trial'],r['id']]
  for f in fields:cmp(r,f,r[f],a[f])
  for k,name in enumerate(names):cmp(r,'floor_'+name,r['floors'][k],a['floors'][name])
  cmp(r,'floor_offset',r['offset'],a['floors']['max_offsets'])
  intervals=[(0,4),(4,8),(8,16),(16,32),(32,64)]
  for k,(lo,hi) in enumerate(intervals):
   hit=sum(r['hits'][lo:hi]);opp=sum(r['opportunities'][lo:hi]);cmp(r,'count_'+str(k),hit,a['counts'][k]);cmp(r,'opportunity_'+str(k),opp,a['opportunities'][k]);cmp(r,'occupancy_'+str(k),hit/opp if opp else None,a['occupancy'][k])
  offsets=collections.defaultdict(set)
  for h in packet['H']:offsets[str(h['i'])+','+str(h['j'])].add(h['offset'])
  cmp(r,'pair_offsets',{k:sorted(v) for k,v in offsets.items()},a['pair_offsets'])
 # Rebuild each pair direction directly from the archived per-carrier raw rows.
 fieldnames=['J5','R','C5','J6','C6','B','A','D','offset']+['floor'+str(i) for i in range(1,6)]
 def get(r,k):
  if k in ('J5','C5','J6','C6'):return r[k]
  if k=='B':return 45<=r['S2']<=95
  if k=='A':return None if not r['opportunities'][0] else r['counts'][0]*144<=6*r['opportunities'][0]
  if k=='D':return None if not r['opportunities'][1] else r['counts'][1]*144>=8*r['opportunities'][1]
  if k=='R':return get(r,'B') and get(r,'A') is True and get(r,'D') is True
  if k=='offset':return r['floors']['max_offsets']
  return r['floors'][names[int(k[5:])-1]]
 for lang in ('pooled','en','fi'):
  for left,right in (('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0'),('DICE24_NULL','K0_NULL')):
   ids=sorted(t for t,a in old if a==left and (lang=='pooled' or old[t,a]['language']==lang));target=tables['transitions'][left+'/'+right+'/'+lang]
   for k in fieldnames:
    ct=collections.Counter(('U' if get(old[t,left],k) is None else str(int(get(old[t,left],k))))+('U' if get(old[t,right],k) is None else str(int(get(old[t,right],k)))) for t in ids)
    expected={x:ct[x] for x in ('00','01','10','11')};expected.update({x:y for x,y in ct.items() if 'U' in x})
    if target[k]!=expected:diff.append({'pair':left+'/'+right,'language':lang,'field':k,'ours':target[k],'archived':expected})
 oldtables=json.loads((m.ROOT/'results/dice24_gate_anatomy_census_20261030/TABLES.json').read_text())
 for arm in m.ARMS:
  for lang in ('pooled','en','fi'):
   a=tables['groups'][arm+'/'+lang];b=oldtables['groups'][arm+'/'+lang]
   for x,y in [('n','n'),('J5','J5'),('R','R'),('C5','C5'),('J6','J6'),('C6','C6'),('return_patterns','return_patterns'),('within_J5','return_patterns_within_J5'),('outside_J5','return_patterns_outside_J5'),('overlapping_failures_within_J5','overlapping_return_failures_within_J5'),('joint_return','joint_return'),('C5_per_J5','C5_per_J5'),('C5_per_R','C5_per_R')]:
    if a[x]!=b[y]:diff.append({'arm':arm,'language':lang,'field':x,'ours':a[x],'archived':b[y]})
 return diff
def run():
 inject_control='--inject-control' in sys.argv;inject_budget='--inject-budget' in sys.argv
 if not preflight(not inject_control,0 if inject_budget else m.START+10800-time.time()):return
 if inject_control or inject_budget:raise AssertionError('injected stop failed')
 marker=os.environ.get('STEP656_READ_MARKER')
 if marker:pathlib.Path(marker).write_text('cohort read begins')
 m.clock('continuation_before_authentication');deps=m.manifest_auth();q,ids=m.authenticate();auth=identity(q,ids);d={(r['trial'],r['id']):r for r in q};m.dump(P/'CONTINUATION_AUTH.json',auth);m.clock('continuation_authentication_checkpoint')
 m.clock('continuation_before_controls');c=m.controls();c.update(m.more_controls());c.update(m.extended(q));c['actual_entrypoint_probes']=entry_probes();c['asymmetric_writer']=writer_controls();c['status']='PASS';c.pop('remaining');m.dump(P/'CONTINUATION_CONTROLS.json',c);m.clock('continuation_controls_checkpoint')
 if not preflight(c['status']=='PASS',m.START+10800-time.time()):return
 m.clock('continuation_before_pilot');sample=[]
 for lang in ('en','fi'):sample.extend([t for t in ids if d[t,'DICE24']['language']==lang][:2])
 subset=[r for r in q if r['trial'] in sample];start=time.monotonic();rows=[m.measure(r) for r in subset];chars=m.physical(subset);m.discover(subset,G/'continuation_pilot_discovery');assert all(oracle.discover(r['S'])==r['H'] for r in subset);new=m.regenerate(subset,'continuation_pilot_regeneration');assert {(r['trial'],r['id']):r for r in rows}=={(r['trial'],r['id']):m.measure(r) for r in new};m.writer(rows,G/'continuation_pilot',False)
 elapsed=time.monotonic()-start;forecast=2*elapsed*32+1200;remaining=m.START+10800-time.time();ok=m.gate(True,forecast,remaining);m.dump(P/'CONTINUATION_PILOT.json',{'status':'PASS' if ok else 'INCOMPLETE_RUNTIME','trials':sample,'carriers':16,'seconds':elapsed,'forecast_twice_plus_reserve':forecast,'remaining':remaining,'physical_original_characters':chars});m.clock('continuation_pilot_checkpoint')
 if not ok:return
 m.clock('continuation_before_census');rows=[m.measure(r) for r in q];m.dump(G/'continuation_rows.json',rows);tables=m.writer(rows,G/'continuation_census');m.dump(P/'CONTINUATION_TABLES.json',tables);m.clock('continuation_census_checkpoint')
 m.clock('continuation_before_validation');diff=archive_compare(rows,q,tables);selected=[]
 for lang in ('en','fi'):selected.extend([t for t in ids if d[t,'DICE24']['language']==lang][:4])
 subset=[r for r in q if r['trial'] in selected];rmap={(x['trial'],x['id']):x for x in rows}
 for p in q:
  r=rmap[p['trial'],p['id']];hits=[0]*64;opp=[0]*64
  for a,b in itertools.combinations(p['S'],2):
   n=min(len(a),len(b));div=next((i for i in range(n) if a[i]!=b[i]),n)
   if 0<div<n:
    for lag in range(1,min(65,n-div)):
     opp[lag-1]+=1;hits[lag-1]+=a[div+lag]==b[div+lag]
  if hits!=r['hits'] or opp!=r['opportunities']:diff.append({'trial':p['trial'],'id':p['id'],'field':'lag_recount'})
 for p in subset:
  h=oracle.discover(p['S']);g=oracle.recount(p['S'],h);r=rmap[p['trial'],p['id']]
  if h!=p['H']:diff.append({'trial':p['trial'],'id':p['id'],'field':'literal_discovery'})
  for k,v in g.items():
   if v!=r[k]:diff.append({'trial':p['trial'],'id':p['id'],'field':'oracle_'+k,'ours':r[k],'oracle':v})
 chars=m.physical(subset);new=m.regenerate(subset,'continuation_validation_regeneration');assert all(m.measure(p)==rmap[p['trial'],p['id']] for p in new)
 v={'verdict':'DISCREPANCY' if diff else 'CLASSIFICATION_REPLICATES','differences':diff,'lag_arrays':512,'oracle_blocks':selected,'oracle_carriers':32,'physical_original_characters':chars,'regenerated_packets':len(new),'shared_generator':'seed replay, not independent source law','archive_comparison':'616 raw graph, floors, lag-bin counts and opportunities, occupancy, offsets and all paired gate transitions; 634 group summaries'};m.dump(P/'CONTINUATION_VALIDATION.json',v);m.clock('continuation_validation_checkpoint')
if __name__=='__main__':
 try:run()
 except Exception as e:
  m.dump(P/'CONTINUATION_FAILURE.json',{'type':type(e).__name__,'message':str(e)});raise
