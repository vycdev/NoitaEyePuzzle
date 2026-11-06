"""Correction-set shrinking and model rotation for exact puzzle core proofs."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_core_random import native
from m92_1120_stage1 import check

def complete(hint,n=83):
 p=dict(hint);used={v for g,v in p.items() if g!=n};free=iter(sorted(set(range(n))-used))
 for g in range(n):
  if g not in p:p[g]=next(free)
 p.setdefault(n,0);return sorted(p.items())
def badfacts(m,fs,hint,n=83,A=27):return [f for f in fs if not literal_witness(m,[f],hint,n,A)]
def local(m,sub,hint,seed,cap=1,n=83,A=27,B=9):
 bad=badfacts(m,sub,hint,n,A);free={g for f in bad for g in f['edge'][:2]};neighbors=collections.defaultdict(set)
 for f in sub:
  u,v=f['edge'][:2];neighbors[u].add(v);neighbors[v].add(u)
 trials=[]
 for radius in [0,1,2]:
  if radius:free |= set().union(*(neighbors[g] for g in list(free))) if free else set()
  fixed=[(g,x) for g,x in hint if g not in free and g!=n]
  o=native(m,sub,cap=cap,seed=seed+radius,hint=hint,supplied=fixed,n=n,A=A,B=B);trials.append(dict(radius=radius,fixed=len(fixed),status=o['status'],seconds=o['seconds'],nodes=o['nodes']))
  if o['status']=='SAT':return o,trials
 return dict(status='CAPPED'),trials

def controls():
 clock('stage5_rotation_controls_before');rows=[]
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);bad=copy.deepcopy(x['ciphertext']);bad[0][1]=bad[0][0];fs=physical_facts(bad,3,5);hint=complete([(g,x['naming'].index(g)) for g in range(5)]+[(5,x['q'])],5);bf=badfacts(r['model'],fs,hint,5,2);assert bf
  # The known legal coordinate assignment realizes exactly the complement of
  # its violated facts. Adding one of those facts is an exact finite query.
  base=[f for f in fs if f not in bf];assert literal_witness(r['model'],base,hint,5,2)
  for f in bf:
   sub=base+[f];o=native(r['model'],sub,cap=3,seed=1120994000,hint=hint,n=5,A=2,B=3);ind=check(r['model'],sub,'literal',cap=3,n=5,A=2,B=3);assert o['status']==ind['status']
   if o['status']=='SAT':assert {g['id'] for g in badfacts(r['model'],fs,complete(o['assignment'],5),5,2)}<={g['id'] for g in bf if g['id']!=f['id']}
   rows.append(dict(model=r['model'],kind='correction_shrink',status=o['status']))
  lo,tr=local(r['model'],base,hint,1120994000,n=5,A=2,B=3);assert lo['status']=='SAT';rows.append(dict(model=r['model'],kind='conditional_model_rotation',status='SAT'))
 write(R/'CORE_ROTATION_CONTROLS1120.json',dict(status='PASS',checks=len(rows),rows=rows,source=pin('scripts/m92_1120_core_rotation.py')))
 write(R/'CORE_ROTATION_PROTOCOL1120.json',dict(status='PROOF_COMPLETION_ONLY',source=pin('scripts/m92_1120_core_rotation.py'),algorithm='Shrink violated-fact correction sets from a supplied coordinate assignment. The complement is constructively SAT. An unrestricted UNSAT query reduces the known UNSAT core; a SAT query strictly shrinks the violated set. One violation certifies necessity of that fact. Subsequent model rotation uses partial coordinate fixing for SAT discovery only, then unrestricted exact finite enumeration. Conditional UNSAT never excludes the unrestricted problem. Every accepted witness is literally checked; final whole core UNSAT uses independent forward-chart literal enumeration.',native=pin('scripts/m92_1120_core_random.cpp'),deadline_awake=11100,Eye_censuses=0,Eye_decodes=0))
 clock('stage5_rotation_controls_complete',checks=len(rows));checkpoint('stage5 qualify correction shrinking and literal model-rotation witnesses')
def run():
 clock('stage5_rotation_completion_before');from m92_1120_solver import pushed
 pushed(R/'CORE_ROTATION_PROTOCOL1120.json');(G/'core_rotation.pid').write_text(str(os.getpid()));c=read(R/'EYE_CENSUS1120.json');done=[]
 for row in c['rows']:
  if not row.get('core') or row['core']['status']=='DELETION_MINIMAL_CERTIFIED':continue
  m=row['model'];initial=read(ROOT/row['core']['receipt']['path']);fs=initial['facts'].copy();nec={v['deleted_id']:v['assignment'] for v in initial['necessity']};hint=complete(read(G/f'core_random_initial_hint_{m}.json')['best_assignment']);calls=[];counter=0;started=time.monotonic()
  def save():write(G/f'core_rotation_{m}.json',dict(facts=fs,necessary=nec,hint=hint,calls=calls))
  # Obtain the first critical-fact witness, or a smaller certified UNSAT set.
  for cap in [3,12,60]:
   for _ in range(8):
    bf=badfacts(m,fs,hint);assert bf,'Known UNSAT core has a complete SAT assignment'
    print('CORRECTION',m,len(fs),len(bf),'cap',cap,flush=True)
    if len(bf)==1:nec[bf[0]['id']]=hint;break
    base=[f for f in fs if f not in bf];changed=False
    for f in bf:
     if (G/'STOP_CORE_ROTATION').exists():raise RuntimeError('Owned helper stop requested')
     sub=base+[f];o,tr=local(m,sub,hint,1120994000+counter,cap=min(1,cap));counter+=3;calls.append(dict(kind='conditional_shrink',facts=len(sub),trials=tr))
     if o['status']!='SAT':o=native(m,sub,cap=cap,seed=1120994000+counter,hint=hint);counter+=1
     calls.append(dict(kind='unrestricted_or_SAT_shrink',facts=len(sub),status=o['status'],seconds=o.get('seconds'),seed=o.get('seed')))
     if o['status']=='SAT':hint=complete(o['assignment']);changed=True;break
     if o['status']=='UNSAT':fs=sub;nec[f['id']]=hint;changed=True;break
    save()
    if nec or not changed:break
   if nec:break
  for cap in [3,12,60]:
   for f in fs.copy():
    if f['id'] in nec:continue
    if (G/'STOP_CORE_ROTATION').exists():raise RuntimeError('Owned helper stop requested')
    if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>10800:break
    sub=[g for g in fs if g['id']!=f['id']];o,tr=local(m,sub,hint,1120994000+counter,cap=min(1,cap));counter+=3;calls.append(dict(kind='conditional_rotation',deleted_id=f['id'],trials=tr))
    if o['status']!='SAT':o=native(m,sub,cap=cap,seed=1120994000+counter,hint=hint);counter+=1
    if o['status']=='UNSAT':fs=sub
    elif o['status']=='SAT':hint=complete(o['assignment']);nec[f['id']]=hint
    calls.append(dict(kind='deletion',deleted_id=f['id'],facts=len(sub),status=o['status'],seconds=o.get('seconds'),seed=o.get('seed')));save();print('ROTATION',m,len(fs),sum(g['id'] in nec for g in fs),o['status'],flush=True)
   if all(f['id'] in nec for f in fs):break
  left=max(1,11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-60);ind=check(m,fs,'literal',cap=min(900,left));necessity=[dict(deleted_id=f['id'],assignment=nec[f['id']]) for f in fs if f['id'] in nec];minimal=ind['status']=='UNSAT' and len(necessity)==len(fs)
  proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=fs,original_facts=initial['original_facts'],necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-started,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same frozen model and physical facts; correction/model-rotation proof completion only, no further Eye census or decode.')
  op=R/f'CORE_FINAL_{m}_ROTATION_1120.json';write(op,proof);row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),type=proof['type'],independent=ind['status']);done.append(dict(model=m,status=proof['status'],facts=len(fs)));write(R/'EYE_CENSUS1120.json',c);write(R/'CORE_ROTATION_COMPLETION1120.json',dict(rows=done));clock('stage5_rotation_design_complete',model=m,status=proof['status'],facts=len(fs))
 clock('stage5_rotation_completion_complete');checkpoint('stage5 independent literal model-rotation minimal-core proof completion')
if __name__=='__main__':globals()[sys.argv[1]]()
