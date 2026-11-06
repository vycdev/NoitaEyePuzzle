"""Sound path-consistency proof helper; no ciphertext census or text selection."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check

def native(m,fs,cap=30,seed=1120996000,hint=None,n=83,A=27,B=9,supplied=None):
 fixed=supplied or [];pref=hint or [];data=core_packet(m,fs,n,A,B)+str(len(fixed))+'\n'+'\n'.join(f'{g} {x}' for g,x in fixed)+'\n'+str(len(pref))+'\n'+'\n'.join(f'{g} {x}' for g,x in pref)+'\n';start=time.monotonic();o=json.loads(subprocess.check_output([str(G/'core_pc_full'),str(cap),str(seed)],input=data,text=True,timeout=cap+5));o['seconds']=time.monotonic()-start
 if o['status']=='SAT':assert literal_witness(m,fs,o['assignment'],n,A)
 return o

def controls():
 clock('stage5_pc_controls_before');subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m92_1120_core_pc_full.cpp'),'-o',str(G/'core_pc_full')],check=True);rows=[]
 for mask in range(64):
  edges=[(u,v) for u in range(3) for v in range(3) if u!=v];fs=[dict(id=i,edge=[u,v,0,0]) for i,(u,v) in enumerate(edges) if mask>>i&1];o=native('SYMMETRIC_RANK',fs,cap=3,n=3,A=1,B=1);ind=check('SYMMETRIC_RANK',fs,'literal',cap=3,n=3,A=1,B=1);assert o['status']==ind['status'];rows.append(dict(kind='all_directed3graph_subsets',mask=mask,status=o['status']))
 rng=random.Random(1120996000)
 for i in range(60):
  m='GRAY_JUMP' if i%2 else 'SYMMETRIC_RANK';fs=[dict(id=j,edge=[rng.randrange(5),rng.randrange(5),rng.randrange(3),rng.randrange(3)]) for j in range(rng.randrange(1,13))];o=native(m,fs,cap=3,n=5,A=2,B=3);ind=check(m,fs,'literal',cap=3,n=5,A=2,B=3);assert o['status']==ind['status'];rows.append(dict(kind='random_reduced',case=i,status=o['status']))
 for r in read(R/'CONTROLS1120.json')['rows']:
  x=read(ROOT/r['full']['artifact']['path']);fs=physical_facts(x['ciphertext']);o=native(r['model'],fs,cap=10,supplied=[(g,x['naming'].index(g)) for g in range(83)]+[(83,x['q'])]);assert o['status']=='SAT';rows.append(dict(kind='full_supplied',model=r['model'],status='SAT'))
 write(R/'CORE_PC_FULL_CONTROLS1120.json',dict(status='PASS',comparisons=len(rows),rows=rows,sources=[pin('scripts/m92_1120_core_pc_full.cpp'),pin('scripts/m92_1120_core_pc_full.py')]))
 write(R/'CORE_PC_FULL_PROTOCOL1120.json',dict(status='PROOF_COMPLETION_ONLY',sources=[pin('scripts/m92_1120_core_pc_full.cpp'),pin('scripts/m92_1120_core_pc_full.py')],algorithm='Every binary support must extend through every third variable: R_ij subset composition(R_ik,R_kj). Removing unsupported pairs and values is sound; independent reduced literal enumeration validates it. Root filtering uses up to90percent of each call and may stop early and retains only necessary restrictions, followed by exact support/injective enumeration. SAT witnesses checked literally, final UNSAT independently proved by the unchanged literal engine.',caps=[90,180],deadline_awake=11100,Eye_censuses=0,Eye_decodes=0))
 clock('stage5_pc_controls_complete',comparisons=len(rows));checkpoint('stage5 qualify exact path-consistency core filtering')
def run():
 clock('stage5_pc_completion_before');from m92_1120_solver import pushed
 pushed(R/'CORE_PC_FULL_PROTOCOL1120.json');(G/'core_pc_full.pid').write_text(str(os.getpid()));c=read(R/'EYE_CENSUS1120.json');row=next(r for r in c['rows'] if r['model']=='SYMMETRIC_RANK');initial=read(ROOT/row['core']['receipt']['path']);fs=initial['facts'].copy();nec={v['deleted_id']:v['assignment'] for v in initial['necessity']};hint=next(iter(nec.values())) if nec else None;calls=[];started=time.monotonic();counter=0
 for cap in [90,180]:
  for f in fs.copy():
   if f['id'] in nec:continue
   if (G/'STOP_CORE_PC_FULL').exists():raise RuntimeError('Owned helper stop requested')
   left=11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-90
   if left<=0:break
   sub=[g for g in fs if g['id']!=f['id']];o=native('SYMMETRIC_RANK',sub,cap=min(cap,left),seed=1120996000+counter,hint=hint);counter+=1
   if o['status']=='UNSAT':fs=sub
   elif o['status']=='SAT':nec[f['id']]=o['assignment'];hint=o['assignment']
   calls.append(dict(deleted_id=f['id'],facts=len(sub),**{k:v for k,v in o.items() if k!='assignment'}));write(G/'core_pc_full_progress.json',dict(facts=fs,necessary=nec,calls=calls));print('PC',len(fs),sum(g['id'] in nec for g in fs),o['status'],o['pc_removed'],o['root_refuted'],flush=True)
  if all(f['id'] in nec for f in fs):break
 left=max(1,11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-45)
 if [f['id'] for f in fs]==[f['id'] for f in initial['facts']]:ind=dict(initial['independent_literal'],reused_unchanged_factset=True)
 else:ind=check('SYMMETRIC_RANK',fs,'literal',cap=min(300,left))
 necessity=[dict(deleted_id=f['id'],assignment=nec[f['id']]) for f in fs if f['id'] in nec];minimal=ind['status']=='UNSAT' and len(necessity)==len(fs)
 proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=fs,original_facts=initial['original_facts'],necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-started,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same frozen model and physical facts; sound path-consistency proof completion only, no further Eye census or decode.')
 op=R/'CORE_FINAL_SYMMETRIC_RANK_PC_FULL_1120.json';write(op,proof)
 if ind['status']=='UNSAT':
  row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),type=proof['type'],independent=ind['status'])
 else:row['candidate_core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),necessity=len(necessity),independent=ind['status'])
 write(R/'EYE_CENSUS1120.json',c);write(R/'CORE_PC_FULL_COMPLETION1120.json',dict(status=proof['status'],facts=len(fs),necessary=len(necessity)));clock('stage5_pc_completion_complete',status=proof['status'],facts=len(fs),necessary=len(necessity));checkpoint('stage5 independently verify path-consistency core proof completion')
if __name__=='__main__':globals()[sys.argv[1]]()
