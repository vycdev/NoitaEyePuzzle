"""Excluded timing, deterministic allocation pruning, then one fresh paired cohort."""
from study661 import *
from final661 import finalizer,markdown,power

def score(p):
 r=T.score(p);z=uf(edges(p['H']));r.update({f:z[f] for f in ('R','J','M')});r['component_histogram']=z['histogram'];r['passage_histogram']=dict(collections.Counter(str(h['length']) for h in p['H']))
 target=load(D/'TARGET_RECOUNT.json')['point'];r['point']=all(r[f]>=target[f] for f in target);r['E']=r['group_corner'] and r['point']
 for f in target:r[f+'_alone']=r[f]>=target[f]
 return r

def generate(stage,base,counts):
 clock(stage+'_before');g=G/stage;g.mkdir(exist_ok=False);jobs=[];order=load(D/'PROTOCOL_661.json')['row_order']
 for i,t in enumerate(C0.balanced(base,max(counts.values()))):
  for a in order:
   if i<counts.get(a,0):jobs.append(dict(id=a,trial=t,stage=stage,null=False))
 save('jobs.json',jobs,g);t0=time.monotonic()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker661.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+CAP-RESERVE-900)],check=True,env=env(),timeout=clock(stage+'_worker_before'))
 seconds=time.monotonic()-t0;clock(stage+'_generation_checkpoint');rs=[];t1=time.monotonic()
 with (g/'rows.jsonl').open('w') as out:
  for p in rows(g/'packets.jsonl'):
   r=score(p);rs.append(r);out.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
   if len(rs)%1024==0:print('scored',stage,len(rs),'/',len(jobs),flush=True)
 scoretime=time.monotonic()-t1;save(stage.upper()+'_CHECKPOINT.json',dict(counts=counts,packets=len(rs),worker_seconds=seconds,score_seconds=scoretime,rows=pin(g/'rows.jsonl'),packets_pin=pin(g/'packets.jsonl')));clock(stage+'_checkpoint');return rs,seconds+scoretime

def aggregate(rs,order=None):
 order=order or load(D/'PROTOCOL_661.json')['row_order'];result={}
 for scope in ('all','en','fi'):
  result[scope]={}
  for a in order:
   v=[r for r in rs if r['id']==a and (scope=='all' or r['language']==scope)]
   if not v:continue
   n=len(v);c=[r for r in v if r['group_corner']];cj=[r for r in c if r['J_alone']]
   z={'n':n,'books':dict(collections.Counter(str(r['book']['id']) for r in v)),'doubles':sum(r['doubles'] for r in v),'groups_with_doubles':sum(r['doubles']>0 for r in v),'features':{f:{'overall':qs([r[f] for r in v]),'corners':qs([r[f] for r in c])} for f in ('J','R','M','S2','E8')},'pooled_passage_lengths':dict(sum((collections.Counter(r['passage_histogram']) for r in v),collections.Counter())),'pooled_component_sizes':dict(sum((collections.Counter(r['component_histogram']) for r in v),collections.Counter()))}
   for f in ('joint','group_corner','E','point','R_alone','J_alone','M_alone','run13'):
    k=sum(bool(r[f]) for r in v);z[f]={'count':k,'n':n,'exact95':cp(k,n),'zero_is':'Upper confidence bound; no population zero claim' if k==0 else None}
   z['J_at_or_above_within_corners']={'count':len(cj),'n':len(c),'exact95':cp(len(cj),len(c)) if c else None}
   result[scope][a]=z
 return result

def table(z,order=None):
 order=order or load(D/'PROTOCOL_661.json')['row_order'];out=['|Scope|Arm|n|Joints|Corners (95%)|E (95%)|Point alone|R/J/M alone|J high within corners|S2 median|E8 median|13-runs|Doubles|','|---|---|---:|---:|---|---|---:|---|---|---:|---:|---:|---:|']
 def fmt(v):return str(v['count'])+' ['+', '.join(f'{x:.8g}' for x in v['exact95'])+']'
 for s in ('all','en','fi'):
  for a in order:
   if a not in z[s]:continue
   r=z[s][a];out.append('|'+ '|'.join(map(str,[s,a,r['n'],r['joint']['count'],fmt(r['group_corner']),fmt(r['E']),r['point']['count'],'/'.join(str(r[f+'_alone']['count']) for f in ('R','J','M')),str(r['J_at_or_above_within_corners']['count'])+'/'+str(r['group_corner']['count']),r['features']['S2']['overall']['median'],r['features']['E8']['overall']['median'],r['run13']['count'],r['doubles']]))+'|')
 return '\n'.join(out)+'\n'

def feature_table(z,order=None):
 order=order or load(D/'PROTOCOL_661.json')['row_order'];out=['|Scope|Arm|Feature|Overall min /2.5% /median /97.5% /max|Within corners min /2.5% /median /97.5% /max|','|---|---|---|---|---|']
 for s in ('all','en','fi'):
  for a in order:
   if a not in z[s]:continue
   for f,v in z[s][a]['features'].items():out.append('|'+ '|'.join([s,a,f,*[' / '.join(str(v[part][q]) for q in ('min','q025','median','q975','max')) for part in ('overall','corners')]])+'|')
 return '\n'.join(out)+'\n'
def write_tables(rs,d=D,status=None):
 z=aggregate(rs)
 for scope in z:save('SUMMARY_'+scope.upper()+'.json',z[scope],d)
 (d/'TABLES.md').write_text(table(z));(d/'QUANTILES.md').write_text(feature_table(z));v=finalizer(rs,status);save('VERDICT.json',v,d);(d/'VERDICT.md').write_text(markdown(v));return z,v

def rehearsal():
 # Full actual numerical-table writer on serialized, complete rows, before excluded timing.
 specs=load(G/'codec_specs.json');chars=sum(verify(q) for q in specs);assert chars==560
 # Use64 authenticated saved rows perstage1. They carry all actual scorer fields.
 old=list(itertools.islice(rows(S/'generated/main/rows.jsonl'),64));rs=[];target=load(D/'TARGET_RECOUNT.json')['point']
 for r in old:
  if r['id'] not in ORDER:continue
  r=dict(r);r['point']=all(r[f]>=target[f] for f in target);r['E']=r['point'] and r['group_corner'];r['component_histogram']={};r['passage_histogram']={}
  for f in target:r[f+'_alone']=r[f]>=target[f]
  rs.append(r)
 g=G/'writer_rehearsal';g.mkdir(exist_ok=False);write_tables(json.loads(json.dumps(rs,sort_keys=True)),g)
 assert all((g/n).is_file() for n in ('SUMMARY_ALL.json','SUMMARY_EN.json','SUMMARY_FI.json','TABLES.md','QUANTILES.md','VERDICT.json','VERDICT.md'))
 for case in load(D/'FINALIZER_CONTROLS.json'):
  from final661 import fixture
  z=finalizer(json.loads(json.dumps(fixture(case['ke'],case['re'],case['repair']),sort_keys=True)),case['status']);assert markdown(z)==case['rendered']
 save('WRITER_REHEARSAL.json',dict(status='PASS',rows=len(rs),physical_fixture_characters=chars,table_files=[p.name for p in sorted(g.iterdir())],before_timing_and_fresh=True))

def main():
 clock('stage4_before');assert load(D/'CONTROLS.json')['status']=='PASS';rehearsal();protocol=load(D/'PROTOCOL_661.json');counts=protocol['main_counts'].copy()
 save('PRE_FRESH_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(D/n) for n in ('PROTOCOL_661.json','REPAIR_FREEZE.json','final661.py','study661.py','anatomy661.py','run661.py','worker661.cjs','CONTROLS.json','POWER.json','WRITER_REHEARSAL.json')]))
 timing,seconds=generate('timing',661100000,{a:64 for a in counts});per=seconds/len(timing);removed=[]
 def forecast():return 2*per*sum(counts.values())
 # Forecast conservatively reserves15min independent validation and25min delivery.
 for a in ('R_8_0','R_6_2'):
  if forecast()+900<=clock('timing_forecast'):break
  removed.append(a);counts.pop(a)
 if forecast()+900>clock('timing_forecast_final'):
  counts['K0']=counts['R_6_3']=8192;power(8192,'POWER_HALVED.json')
 plan=dict(excluded_timing_packets=len(timing),timing_seconds=seconds,double_forecast_seconds=forecast(),validation_reserve_seconds=900,removed_in_frozen_order=removed,counts=counts,remaining_research_seconds=clock('allocation_freeze'),feasible=forecast()+900<clock('allocation_feasibility'))
 # The pruning comparisons above include validation explicitly below; ownerorder is retained.
 save('ALLOCATION.json',plan)
 if not plan['feasible']:raise TimeoutError('Doubled forecast fails after all authorized pruning; time limit is genuine blocker')
 rs,seconds=generate('main',661200000,counts);status='UNPOWERED' if load(D/('POWER_HALVED.json' if counts['K0']==8192 else 'POWER.json'))['status']=='UNPOWERED' else None
 write_tables(rs,status=status);save('NUMERICAL_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(D.iterdir()) if p.name.startswith('SUMMARY_') or p.name in ('TABLES.md','QUANTILES.md','VERDICT.json','VERDICT.md')],fresh_main_packets=len(rs),seconds=seconds));clock('stage4_checkpoint')
if __name__=='__main__':main()
