"""Propagate certified transition models by single coordinate swaps."""
from m92_1120_sources import *
from m92_1120_core import *
from m92_1120_stage1 import check
from m92_1120_core_rotation import complete

def wave(m,fs,models,cap=20,n=83,A=27,B=9,limit=200000):
 data=core_packet(m,fs,n,A,B)+str(len(models))+'\n'
 for model in models:
  p=dict(complete(model,n));data+=' '.join(str(p[g]) for g in range(n+1))+'\n'
 o=json.loads(subprocess.check_output([str(G/'core_wave_pair'),str(cap),str(limit)],input=data,text=True,timeout=cap+5))
 assert o['status']!='FULL_SAT','Known UNSAT core produced a full SAT model'
 for w in o['witnesses']:assert literal_witness(m,[f for i,f in enumerate(fs) if i!=w['deleted_index']],w['assignment'],n,A)
 return o

def controls():
 clock('stage5_wave_controls_before');subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m92_1120_core_wave_pair.cpp'),'-o',str(G/'core_wave_pair')],check=True);rows=[]
 for n,A in [(3,1),(5,2),(7,2)]:
  fs=[dict(id=0,edge=[0,1,0,0]),dict(id=1,edge=[1,0,0,0])];m='SYMMETRIC_RANK';assert check(m,fs,'literal',n=n,A=A,B=1)['status']=='UNSAT';hint=[(g,g) for g in range(n)]+[(n,0)];o=wave(m,fs,[hint],cap=1,n=n,A=A,B=1);assert {w['deleted_index'] for w in o['witnesses']}=={0,1};rows.append(dict(n=n,A=A,necessary=2))
 r=next(r for r in read(R/'CONTROLS1120.json')['rows'] if r['model']=='SYMMETRIC_RANK');x=read(ROOT/r['full']['artifact']['path']);fs=physical_facts(x['ciphertext']);fs.append(dict(id=9999,edge=[0,0,0,0]));hint=[(g,x['naming'].index(g)) for g in range(83)]+[(83,x['q'])];o=wave('SYMMETRIC_RANK',fs,[hint],cap=.2);assert {w['deleted_index'] for w in o['witnesses']}=={len(fs)-1}
 write(R/'CORE_PAIR_WAVE_CONTROLS1120.json',dict(status='PASS',reduced_models=rows,full_nonzero_self_fault=True,sources=[pin('scripts/m92_1120_core_wave_pair.cpp'),pin('scripts/m92_1120_core_wave_pair.py')]))
 write(R/'CORE_PAIR_WAVE_PROTOCOL1120.json',dict(status='SAT_CERTIFICATES_ONLY',algorithm='Start with literally verified assignments violating exactly one fact. Repair both endpoint coordinates of the one failed fact using at most two swaps, then also try single coordinate swaps or reset changes. Keep models with exactly one failed fact. Each new failed-fact model certifies that deletion SAT. Hash/queue/time limits affect discovery only, never exclusion. Independent literal verification of every witness and final UNSAT remain mandatory.',sources=[pin('scripts/m92_1120_core_wave_pair.cpp'),pin('scripts/m92_1120_core_wave_pair.py')],deadline_awake=11100,Eye_censuses=0,Eye_decodes=0))
 clock('stage5_wave_controls_complete');checkpoint('stage5 qualify one-violation swap model rotation certificates')
def run():
 clock('stage5_wave_completion_before');from m92_1120_solver import pushed
 pushed(R/'CORE_PAIR_WAVE_PROTOCOL1120.json');c=read(R/'EYE_CENSUS1120.json');row=next(r for r in c['rows'] if r['model']=='SYMMETRIC_RANK');initial=read(ROOT/row['core']['receipt']['path']);progress=read(G/'core_rotation_SYMMETRIC_RANK.json');fs=progress['facts'];nec={int(k):v for k,v in progress['necessary'].items()};assert nec;models=list(nec.values());calls=[];started=time.monotonic()
 for i in range(4):
  o=wave('SYMMETRIC_RANK',fs,models,cap=30,limit=200000);calls.append(dict(status=o['status'],states=o['states'],visited=o['visited'],proposals=o['proposals'],witnesses=len(o['witnesses'])))
  write(G/'core_pair_wave_last.json',o);before=len(nec)
  for v in o['witnesses']:nec[fs[v['deleted_index']]['id']]=v['assignment']
  models=list(nec.values());write(G/'core_pair_wave_progress.json',dict(facts=fs,necessary=nec,calls=calls));print('WAVE',len(fs),len(nec),calls[-1],flush=True)
  if len(nec)==len(fs) or len(nec)==before:break
 ind=check('SYMMETRIC_RANK',fs,'literal',cap=120);necessity=[dict(deleted_id=f['id'],assignment=nec[f['id']]) for f in fs if f['id'] in nec];minimal=ind['status']=='UNSAT' and len(necessity)==len(fs)
 proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=fs,original_facts=initial['original_facts'],necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-started,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same frozen model and physical facts; swap transition-model certificate completion only, no further Eye census or decode.')
 op=R/'CORE_FINAL_SYMMETRIC_RANK_PAIR_WAVE_1120.json';write(op,proof);row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),type=proof['type'],independent=ind['status']);write(R/'EYE_CENSUS1120.json',c);write(R/'CORE_PAIR_WAVE_COMPLETION1120.json',dict(status=proof['status'],facts=len(fs),necessary=len(nec)));clock('stage5_wave_completion_complete',status=proof['status'],facts=len(fs),necessary=len(nec));checkpoint('stage5 literal swap-wave core certificate completion')
if __name__=='__main__':globals()[sys.argv[1]]()
