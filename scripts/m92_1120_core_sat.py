"""Certified constructive witnesses plus exact literal core proof completion."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check

def sa(m,fs,cap=1,seed=1120992000,hint=None,n=83,A=27,B=9):
 data=core_packet(m,fs,n,A,B)
 if hint:
  pos=dict(hint);free=iter(sorted(set(range(n))-{pos[g] for g in range(n) if g in pos}))
  for g in range(n):
   if g not in pos:pos[g]=next(free)
  data+=str(n+1)+'\n'+' '.join(str(pos.get(g,0)) for g in range(n+1))+'\n'
 o=json.loads(subprocess.check_output([str(G/'core_witness'),str(cap),str(seed)],input=data,text=True,timeout=cap+5));o['seed']=seed
 if o['status']=='SAT':assert literal_witness(m,fs,o['best_assignment'],n,A)
 for v in o['deletion_witnesses']:
  assert literal_witness(m,[f for i,f in enumerate(fs) if i!=v['deleted_index']],v['assignment'],n,A)
 return o

def controls():
 clock('stage5_constructive_controls_before');subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m92_1120_core_witness.cpp'),'-o',str(G/'core_witness')],check=True);rows=[]
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);ct=x['ciphertext'];bad=copy.deepcopy(ct);bad[0][1]=bad[0][0]
  for kind,cy in [('plant',ct),('fault',bad),('subset',ct)]:
   fs=physical_facts(cy,3,5);fs=fs[::3] if kind=='subset' else fs;o=sa(r['model'],fs,n=5,A=2,B=3);ind=check(r['model'],fs,'literal',cap=10,n=5,A=2,B=3);assert o['status']==ind['status'];rows.append(dict(model=r['model'],kind=kind,status=o['status'],exact_small_enumeration=True))
  x=read(ROOT/r['full']['artifact']['path']);fs=physical_facts(x['ciphertext']);hint=[(g,x['naming'].index(g)) for g in range(83)]+[(83,x['q'])];o=sa(r['model'],fs,cap=.05,hint=hint);assert o['status']=='SAT' and o['best_energy']==0;rows.append(dict(model=r['model'],kind='full_supplied_coordinate',status='SAT'))
  o=sa(r['model'],fs,cap=.05,hint=[z for z in hint if z[0]!=0]);assert o['status']=='SAT' and o['best_energy']==0;rows.append(dict(model=r['model'],kind='partial_hint_completion',status='SAT'))
 write(R/'CORE_CONSTRUCTIVE_CONTROLS1120.json',dict(status='PASS',rows=rows,checks=len(rows),sources=[pin('scripts/m92_1120_core_witness.cpp'),pin('scripts/m92_1120_core_sat.py')]))
 write(R/'CORE_CONSTRUCTIVE_PROTOCOL1120.json',dict(status='PROOF_COMPLETION_ONLY',algorithm='Bounded coordinate-swap search supplies SAT witnesses only; every witness is literally checked. Small instances enumerate all permutations/reset coordinates. UNSAT deletions still require the unchanged exact native cert oracle, and final UNSAT requires independent forward-chart literal enumeration.',sources=[pin('scripts/m92_1120_core_witness.cpp'),pin('scripts/m92_1120_core_sat.py')],deadline_awake=11100,no_Eye_census_or_decode=True,binary=pin(G/'core_witness')))
 clock('stage5_constructive_controls_complete',checks=len(rows));checkpoint('stage5 qualify constructive deletion witnesses with exact reduced controls')
def run():
 clock('stage5_constructive_completion_before');from m92_1120_solver import pushed
 pushed(R/'CORE_CONSTRUCTIVE_PROTOCOL1120.json');(G/'core_constructive.pid').write_text(str(os.getpid()));c=read(R/'EYE_CENSUS1120.json');completed=[]
 for row in c['rows']:
  if not row.get('core') or row['core']['status']=='DELETION_MINIMAL_CERTIFIED':continue
  m=row['model'];initial=read(ROOT/row['core']['receipt']['path']);fs=initial['facts'].copy();nec={v['deleted_id']:v['assignment'] for v in initial['necessity']};calls=[];hint=None;started=time.monotonic();counter=0
  def collect(o,base):
   for v in o['deletion_witnesses']:
    f=base[v['deleted_index']]
    if literal_witness(m,[g for g in fs if g['id']!=f['id']],v['assignment']):nec[f['id']]=v['assignment']
  for cap in [5,20,60]:
   o=sa(m,fs,cap=20,seed=1120992000+counter,hint=hint);counter+=1;assert o['status']!='SAT','Known UNSAT core returned a SAT witness';collect(o,fs);hint=o['best_assignment'];calls.append(dict(engine='constructive_full',facts=len(fs),best_energy=o['best_energy'],witnesses=len(o['deletion_witnesses']),proposals=o['proposals'],seed=o['seed']));print('WITNESS',m,len(fs),len(nec),'energy',o['best_energy'],flush=True)
   for f in fs.copy():
    if f['id'] in nec:continue
    if (G/'STOP_CORE_CONSTRUCTIVE').exists():raise RuntimeError('Owned helper stop requested')
    if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>10800:break
    sub=[g for g in fs if g['id']!=f['id']];o=sa(m,sub,cap=.3,seed=1120992000+counter,hint=hint);counter+=1;collect(o,sub)
    if o['status']=='SAT':nec[f['id']]=o['best_assignment'];hint=o['best_assignment'];status='SAT_CONSTRUCTIVE'
    else:
     o=check(m,sub,'cert',cap=cap);status=o['status']
     if status=='UNSAT':fs=sub
     elif status=='SAT':nec[f['id']]=o['assignment'];hint=o['assignment']
    calls.append(dict(engine='deletion',deleted_id=f['id'],facts=len(sub),cap=cap,status=status));write(G/f'core_constructive_{m}.json',dict(facts=fs,necessary=nec,calls=calls));print('DELETE',m,'facts',len(fs),'necessary',sum(g['id'] in nec for g in fs),'status',status,flush=True)
   if all(f['id'] in nec for f in fs):break
  remaining=max(1,11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-60);ind=check(m,fs,'literal',cap=min(900,remaining));necessity=[dict(deleted_id=f['id'],assignment=nec[f['id']]) for f in fs if f['id'] in nec];minimal=ind['status']=='UNSAT' and len(necessity)==len(fs)
  proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=fs,original_facts=initial['original_facts'],necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-started,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same fixed model and physical facts; only proof machinery changes, never another Eye census or decode.')
  op=R/f'CORE_FINAL_{m}_CONSTRUCTIVE_1120.json';write(op,proof);row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),type=proof['type'],independent=ind['status']);completed.append(dict(model=m,status=proof['status'],facts=len(fs)));write(R/'EYE_CENSUS1120.json',c);write(R/'CORE_CONSTRUCTIVE_COMPLETION1120.json',dict(rows=completed));clock('stage5_constructive_design_complete',model=m,status=proof['status'],facts=len(fs))
 clock('stage5_constructive_completion_complete');checkpoint('stage5 independent literal proof completion with certified deletion witnesses')
if __name__=='__main__':globals()[sys.argv[1]]()
