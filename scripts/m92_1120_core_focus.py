"""Exact finite enumeration with randomized traversal and literal witnesses."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check

def native(m,fs,cap=3,seed=1120993000,hint=None,n=83,A=27,B=9,supplied=None,focus=None):
 data=core_packet(m,fs,n,A,B);fixed=supplied or [];pref=hint or [];data+=str(len(fixed))+'\n'+'\n'.join(f'{g} {x}' for g,x in fixed)+'\n'+str(len(pref))+'\n'+'\n'.join(f'{g} {x}' for g,x in pref)+'\n';started=time.monotonic();o=json.loads(subprocess.check_output([str(G/'core_focus'),str(cap),str(seed),*map(str,focus or [])],input=data,text=True,timeout=cap+5));o['seconds']=time.monotonic()-started;o['seed']=seed
 if o['status']=='SAT':assert literal_witness(m,fs,o['assignment'],n,A)
 return o

def controls():
 clock('stage5_random_controls_before');subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m92_1120_core_focus.cpp'),'-o',str(G/'core_focus')],check=True);rows=[]
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['reduced']['artifact']['path']);bad=copy.deepcopy(x['ciphertext']);bad[0][1]=bad[0][0]
  for kind,cy in [('plant',x['ciphertext']),('fault',bad),('subset',x['ciphertext'])]:
   fs=physical_facts(cy,3,5);fs=fs[::3] if kind=='subset' else fs;ind=check(r['model'],fs,'literal',cap=10,n=5,A=2,B=3)
   for seed in [1120993000,1120993001]:
    o=native(r['model'],fs,n=5,A=2,B=3,seed=seed,focus=sorted({g for f in fs for g in f['edge'][:2]})[:2]);assert o['status']==ind['status'];rows.append(dict(model=r['model'],kind=kind,seed=seed,status=o['status']))
 r=next(r for r in read(R/'CONTROLS1120.json')['rows'] if r['model']=='SYMMETRIC_RANK');x=read(ROOT/r['full']['artifact']['path']);fs=physical_facts(x['ciphertext']);o=native('SYMMETRIC_RANK',fs,supplied=[(g,x['naming'].index(g)) for g in range(83)]+[(83,x['q'])]);assert o['status']=='SAT'
 o=native('SYMMETRIC_RANK',fs,hint=[(g,x['naming'].index(g)) for g in range(83)]+[(83,x['q'])],focus=[72,69]);assert o['status']=='SAT'
 write(R/'CORE_FOCUS_CONTROLS1120.json',dict(status='PASS',reduced_comparisons=len(rows),rows=rows,full_supplied_key=True,sources=[pin('scripts/m92_1120_core_focus.cpp'),pin('scripts/m92_1120_core_focus.py')]))
 write(R/'CORE_FOCUS_PROTOCOL1120.json',dict(status='PROOF_COMPLETION_ONLY',algorithm='Identical exact finite support/injectivity enumeration as the original cert tool; branch on the two proven critical-edge endpoints first, randomize their values, and keep ordinary exact support/injectivity enumeration afterward. Preferences are branch-order hints, never fixed assignments. Every SAT witness is checked literally. CAPPED is UNKNOWN. Final UNSAT still requires the original independent forward-chart literal enumeration.',sources=[pin('scripts/m92_1120_core_focus.cpp'),pin('scripts/m92_1120_core_focus.py')],caps=[12,60,120],deadline_awake=11100,Eye_censuses=0,Eye_decodes=0,threads=1))
 clock('stage5_random_controls_complete',checks=len(rows)+2);checkpoint('stage5 qualify alternate exact traversal for core deletion witnesses')
def run():
 clock('stage5_random_completion_before');from m92_1120_solver import pushed
 from m92_1120_core_sat import sa
 pushed(R/'CORE_FOCUS_PROTOCOL1120.json');(G/'core_focus.pid').write_text(str(os.getpid()));c=read(R/'EYE_CENSUS1120.json');done=[]
 for row in c['rows']:
  if not row.get('core') or row['core']['status']=='DELETION_MINIMAL_CERTIFIED':continue
  m=row['model'];initial=read(ROOT/row['core']['receipt']['path']);fs=initial['facts'].copy();nec={v['deleted_id']:v['assignment'] for v in initial['necessity']};calls=[];started=time.monotonic();counter=0
  progress=read(G/f'core_rotation_{m}.json');nec.update({int(k):v for k,v in progress['necessary'].items()});hint=next(iter(nec.values()));critical=next(f for f in fs if f['id'] in nec);focus=critical['edge'][:2]
  for cap in [12,60,120]:
   for f in fs.copy():
    if f['id'] in nec:continue
    if (G/'STOP_CORE_FOCUS').exists():raise RuntimeError('Owned helper stop requested')
    if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()>10800:break
    sub=[g for g in fs if g['id']!=f['id']];o=native(m,sub,cap=cap,seed=1120993000+counter,hint=hint,focus=focus);counter+=1
    if o['status']=='UNSAT':fs=sub
    elif o['status']=='SAT':nec[f['id']]=o['assignment'];hint=o['assignment']
    calls.append(dict(deleted_id=f['id'],facts=len(sub),status=o['status'],seconds=o['seconds'],seed=o['seed'],nodes=o['nodes']));write(G/f'core_focus_{m}.json',dict(facts=fs,necessary=nec,calls=calls));print('FOCUS',m,len(fs),sum(g['id'] in nec for g in fs),o['status'],round(o['seconds'],3),flush=True)
   if all(f['id'] in nec for f in fs):break
  left=max(1,11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-60);ind=check(m,fs,'literal',cap=min(900,left));necessity=[dict(deleted_id=f['id'],assignment=nec[f['id']]) for f in fs if f['id'] in nec];minimal=ind['status']=='UNSAT' and len(necessity)==len(fs)
  proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=fs,original_facts=initial['original_facts'],necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-started,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same frozen model and physical facts; traversal changes only, no further Eye census or decode.')
  op=R/f'CORE_FINAL_{m}_FOCUS_1120.json';write(op,proof);row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),type=proof['type'],independent=ind['status']);done.append(dict(model=m,status=proof['status'],facts=len(fs)));write(R/'EYE_CENSUS1120.json',c);write(R/'CORE_FOCUS_COMPLETION1120.json',dict(rows=done));clock('stage5_random_design_complete',model=m,status=proof['status'],facts=len(fs))
 clock('stage5_random_completion_complete');checkpoint('stage5 independent literal alternate-traversal minimal-core proof completion')
if __name__=='__main__':globals()[sys.argv[1]]()
