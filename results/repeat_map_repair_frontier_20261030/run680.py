from study680 import *
from final680 import finalizer,markdown,fixture
from power680 import power
def score(p):
 r=T.score(p);z=uf(edges(p['H']));r.update({f:z[f] for f in ('R','J','M')});r['component_histogram']=z['histogram'];r['passage_histogram']=dict(collections.Counter(str(h['length']) for h in p['H']))
 target=load(D/'TARGET_RECOUNT.json')['point'];r['point']=all(r[f]>=target[f] for f in target);r['E']=r['group_corner'] and r['point']
 for f in target:r[f+'_alone']=r[f]>=target[f]
 return r

def generate(stage,base,counts):
 clock(stage+'_before');g=G/stage;g.mkdir(exist_ok=False);jobs=[];order=load(D/'PROTOCOL_680.json')['row_order']
 for i,t in enumerate(C0.balanced(base,max(counts.values()))):
  for a in order:
   if i<counts.get(a,0):jobs.append(dict(id=a,source=a.split('_',1)[0],arm=a.split('_',1)[1],trial=t,stage=stage,null=False))
 save('jobs.json',jobs,g);t0=time.monotonic()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker680.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+CAP-RESERVE-900)],check=True,env=env(),timeout=clock(stage+'_worker_before'))
 seconds=time.monotonic()-t0;clock(stage+'_generation_checkpoint');rs=[];t1=time.monotonic()
 with (g/'rows.jsonl').open('w') as out:
  for p in rows(g/'packets.jsonl'):
   r=score(p);rs.append(r);out.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
   if len(rs)%4096==0:print('scored',stage,len(rs),'/',len(jobs),flush=True)
 scoretime=time.monotonic()-t1;save(stage.upper()+'_CHECKPOINT.json',dict(counts=counts,packets=len(rs),worker_seconds=seconds,score_seconds=scoretime,rows=pin(g/'rows.jsonl'),packets_pin=pin(g/'packets.jsonl')));clock(stage+'_checkpoint');return rs,seconds+scoretime

def aggregate(rs,order=None):
 order=order or load(D/'PROTOCOL_680.json')['row_order'];result={}
 for scope in ('all','en','fi'):
  result[scope]={}
  for a in order:
   v=[r for r in rs if r['id']==a and (scope=='all' or r['language']==scope)]
   if not v:continue
   n=len(v);c=[r for r in v if r['group_corner']];cj=[r for r in c if r['J_alone']]
   z={'n':n,'books':dict(collections.Counter(str(r['book']['id']) for r in v)),'doubles':sum(r['doubles'] for r in v),'groups_with_doubles':sum(r['doubles']>0 for r in v),'E_with_E8_le_0227':sum(r['E'] and r['E8'] is not None and r['E8']<=.227 for r in v),'features':{f:{'overall':qs([r[f] for r in v]),'corners':qs([r[f] for r in c])} for f in ('J','R','M','S2','E8')},'pooled_passage_lengths':dict(sum((collections.Counter(r['passage_histogram']) for r in v),collections.Counter())),'pooled_component_sizes':dict(sum((collections.Counter(r['component_histogram']) for r in v),collections.Counter()))}
   for f in ('joint','group_corner','E','point','R_alone','J_alone','M_alone','run13'):
    k=sum(bool(r[f]) for r in v);z[f]={'count':k,'n':n,'exact95':cp(k,n),'zero_is':'Upper confidence bound; no population zero claim' if k==0 else None}
   z['J_at_or_above_within_corners']={'count':len(cj),'n':len(c),'exact95':cp(len(cj),len(c)) if c else None}
   result[scope][a]=z
 return result

def table(z,order=None):
 order=order or load(D/'PROTOCOL_680.json')['row_order'];out=['|Scope|Arm|n|Joints|Corners (95%)|E (95%)|Point alone|R/J/M alone|J high within corners|S2 median|E8 median|13-runs|Doubles|','|---|---|---:|---:|---|---|---:|---|---|---:|---:|---:|---:|']
 def fmt(v):return str(v['count'])+' ['+', '.join(f'{x:.8g}' for x in v['exact95'])+']'
 for s in ('all','en','fi'):
  for a in order:
   if a not in z[s]:continue
   r=z[s][a];out.append('|'+ '|'.join(map(str,[s,a,r['n'],r['joint']['count'],fmt(r['group_corner']),fmt(r['E']),r['point']['count'],'/'.join(str(r[f+'_alone']['count']) for f in ('R','J','M')),str(r['J_at_or_above_within_corners']['count'])+'/'+str(r['group_corner']['count']),r['features']['S2']['overall']['median'],r['features']['E8']['overall']['median'],r['run13']['count'],r['doubles']]))+'|')
 return '\n'.join(out)+'\n'

def feature_table(z,order=None):
 order=order or load(D/'PROTOCOL_680.json')['row_order'];out=['|Scope|Arm|Feature|Overall min /2.5% /median /97.5% /max|Within corners min /2.5% /median /97.5% /max|','|---|---|---|---|---|']
 for s in ('all','en','fi'):
  for a in order:
   if a not in z[s]:continue
   for f,v in z[s][a]['features'].items():out.append('|'+ '|'.join([s,a,f,*[' / '.join(str(v[part][q]) for q in ('min','q025','median','q975','max')) for part in ('overall','corners')]])+'|')
 return '\n'.join(out)+'\n'
def write_tables(rs,d=D,status=None,confirmation=None):
 z=aggregate(rs)
 for scope in z:save('SUMMARY_'+scope.upper()+'.json',z[scope],d)
 (d/'TABLES.md').write_text(table(z));(d/'QUANTILES.md').write_text(feature_table(z));v=finalizer(rs,status,confirmation);save('VERDICT.json',v,d);(d/'VERDICT.md').write_text(markdown(v));return z,v


def rehearsal():
 clock('writer_rehearsal_before');old=list(itertools.islice(rows(S/'generated/main/rows.jsonl'),128));rs=[];target=load(D/'TARGET_RECOUNT.json')['point']
 aliases={'K0':['S0_K0','S3_K0','S3x_K0'],'R_6_3':['S0_R_6_3','S3_R_6_3','S3x_R_6_3'],'R_8_0':['S0_R_8_0'],'R_6_2':['S0_R_6_1'],'R_4_3':['S0_R_8_1']}
 for r in old:
  for a in aliases[r['id']]:
   v=dict(r,id=a,component_histogram={},passage_histogram={});v['point']=all(v[f]>=target[f] for f in target);v['E']=v['point'] and v['group_corner']
   for f in target:v[f+'_alone']=v[f]>=target[f]
   rs.append(v)
 g=G/'writer_rehearsal';g.mkdir(exist_ok=False);write_tables(json.loads(json.dumps(rs,sort_keys=True)),g)
 cases=load(D/'FINALIZER_CONTROLS.json')
 for c in cases:
  rr=fixture(c['kind']);cc=rr if c['confirmation'] else [];assert markdown(finalizer(rr,c['status'],cc))==c['rendered']
 save('WRITER_REHEARSAL.json',dict(status='PASS',rows=len(rs),files=[p.name for p in sorted(g.iterdir())],all_verdict_renderers=len(cases),before_fresh=True));clock('stage3_complete_checkpoint')

def main():
 clock('stage4_before');assert load(D/'CONTROLS.json')['status']=='PASS';rehearsal();protocol=load(D/'PROTOCOL_680.json');counts=protocol['main_counts'].copy()
 save('PRE_FRESH_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(D.iterdir()) if p.suffix in ('.py','.cjs') or p.name in ('PROTOCOL_680.json','SOURCE_LAW.md','MECHANISM_PROOF.md','AUTHENTICATION.json','CONTROLS.json','POWER.json','WRITER_REHEARSAL.json')]))
 timing,seconds=generate('timing',680100000,{a:64 for a in counts});wt=load(G/'timing/packets.jsonl.TIMING.json');score_seconds=load(D/'TIMING_CHECKPOINT.json')['score_seconds'];n=len(timing);removed=[]
 # Base generation once per block; serial encoders/detectors per arm; scoring per packet.
 perbase=wt['baseSeconds']/64;perarm={a:s/64 for a,s in wt['armSeconds'].items()};fixed=max(0,seconds-wt['totalSeconds']-score_seconds);perscore=score_seconds/n
 def forecast():return 2*(fixed+perbase*max(counts.values())+sum((perarm[a]+perscore)*num for a,num in counts.items()))
 for operation in ('drop_S3x','halve_R80','halve_R61','halve_S3'):
  if forecast()+900<=clock('allocation_forecast'):break
  removed.append(operation)
  if operation=='drop_S3x':counts={a:num for a,num in counts.items() if not a.startswith('S3x_')}
  elif operation=='halve_R80':counts['S0_R_8_0']//=2
  elif operation=='halve_R61':counts['S0_R_6_1']//=2
  else:
   for a in ('S3_K0','S3_R_6_3'):
    if a in counts:counts[a]//=2
 powerfile='POWER.json'
 if removed:
  powerfile='POWER_ALLOCATION.json';power({a:counts[a] for a in protocol['candidates'] if a in counts},powerfile)
 plan=dict(counts=counts,excluded_timing=64,worker_components=wt,fixed_setup_seconds=fixed,per_base_seconds=perbase,per_arm_seconds=perarm,per_score_seconds=perscore,double_forecast_seconds=forecast(),validation_reserve=900,pruning=removed,powerfile=powerfile,feasible=forecast()+900<=clock('allocation_freeze'))
 save('ALLOCATION.json',plan);assert plan['feasible'],'Time limit: doubled forecast does not fit after permitted pruning'
 rs,_=generate('main',680200000,counts);status='UNPOWERED' if load(D/powerfile)['status']=='UNPOWERED' else None
 write_tables(rs,status=status);pre=finalizer(rs);good=pre['all']['qualifying'];save('DISCOVERY_SEAL.json',dict(qualifying=good,files=[pin(D/n) for n in ('SUMMARY_ALL.json','SUMMARY_EN.json','SUMMARY_FI.json','TABLES.md','QUANTILES.md','VERDICT.json','VERDICT.md')]))
 confirmation=[]
 # Each pooled qualifying candidate gets its own fresh paired K0, including sources.
 for i,a in enumerate(good):
  b=a.split('_',1)[0]+'_K0';cc={b:16384,a:16384};rr,_=generate('confirmation_'+str(i+1),680400000+100000*i,cc);confirmation.extend(rr)
 save('CONFIRMATION.json',dict(qualifying=good,groups=len(confirmation),stages=['confirmation_'+str(i+1) for i in range(len(good))],not_run_reason=None if good else 'No pooled candidate qualified; no confirmation authorized by frozen rule.'))
 if confirmation:
  cg=G/'confirmation_tables';cg.mkdir(exist_ok=False);write_tables(confirmation,cg,status=status)
 write_tables(rs,status=status,confirmation=confirmation)
 save('NUMERICAL_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(D/n) for n in ('SUMMARY_ALL.json','SUMMARY_EN.json','SUMMARY_FI.json','TABLES.md','QUANTILES.md','VERDICT.json','VERDICT.md')],main_packets=len(rs),confirmation_packets=len(confirmation)));clock('stage4_and5_checkpoint')
if __name__=='__main__':main()
