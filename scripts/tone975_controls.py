"""Full-size agreements, supplied components and deliberate model faults."""
from tone975_run import *

def front(tag,p,key,cap=60):
 p=copy.deepcopy(p);p['fixed']=key;p['class_digest']=digest(groups(False));p['family']=0
 inp=G/'inputs'/f'{tag}.json';out=G/'outputs'/f'{tag}.json';write(inp,p)
 tic=time.monotonic()
 subprocess.run([sys.executable,'-B',str(ROOT/'scripts/tone975_frontend.py'),str(inp),str(out),'--cap',str(cap)],check=True,stdout=subprocess.DEVNULL)
 secs=time.monotonic()-tic;charge(tag,secs)
 write(out.with_suffix('.SEAL.json'),dict(input=pin(inp),output=pin(out),solver=pin(ROOT/'scripts/tone975_frontend.py'),wall_seconds=secs,tag=tag))
 return read(out)

def main():
 boundary('stage1_controls_start');rows=[]
 for i in range(2):
  p=read(OLD/f'generated/inputs/P_TIED_ONE_{i}.json');a=read(OLD/f'generated/answers/P_TIED_ONE_{i}.json');p['crib']=a['source']['pt']
  x=run(f'V3_C_full{i}',p,60,seed=975120000+i)
  g=grade(p,x,a['source']['pt']);assert g['recovered'];rows.append(dict(tag=f'C_full{i}',**g))
  # Exact 970 frontend code, owned imports; supplied key yields direct latent decoding.
  q=copy.deepcopy(p);q['crib']=[[-1]*len(r) for r in p['cipher']]
  z=front(f'V3_C_front{i}',q,a['key']);assert z['status']=='SAT';assert grade(q,z,a['source']['pt'])['recovered']
  z=run(f'V3_C_key{i}',q,20,a['key'],975121000+i);assert grade(q,z,a['source']['pt'])['recovered']
  rows.append(dict(tag=f'V3_C_key{i}',**grade(q,z,a['source']['pt'])))
  for comp in ('read','swaps'):
   z=run(f'V3_C_{comp}{i}',p,30,{comp:a['key'][comp]},975122000+10*i+(comp=='read'))
   g=grade(p,z,a['source']['pt']);assert g['recovered'],(comp,g);rows.append(dict(tag=f'V3_C_{comp}{i}',**g))
 p=read(OLD/'generated/inputs/P_TIED_ONE_0.json');a=read(OLD/'generated/answers/P_TIED_ONE_0.json');p['crib']=a['source']['pt'];faults=[]
 q=copy.deepcopy(p);q['cipher'][0][50]=(q['cipher'][0][50]+1)%83
 z=run('V3_F_glyph',q,15,a['key']);assert z['status']=='UNSAT';faults.append(dict(tag='F_glyph',status=z['status']))
 bad=copy.deepcopy(a['key']);X=sorted(bad['read'])[:14];used=set(sum(bad['swaps'][0][:3],[]));bad['swaps'][0][0][0]=next(x for x in X if x not in used);legal(bad)
 try:family_legal(0,bad);raise RuntimeError('fault generation failed')
 except AssertionError:pass
 q=copy.deepcopy(p);q['cipher']=encrypt(bad,a['source']['pt'])
 z=run('V3_F_family',q,15,bad);assert z['status']=='UNSAT';faults.append(dict(tag='F_family',status=z['status']))
 q=copy.deepcopy(p);pt=copy.deepcopy(a['source']['pt']);h=p['passages'][0];pt[h['j']][h['other_start']]=(pt[h['j']][h['other_start']]+1)%27
 q['cipher']=encrypt(a['key'],pt);q['crib']=[[-1]*len(r) for r in q['cipher']]
 z=run('V3_F_passage',q,15,a['key']);assert z['status']=='UNSAT';faults.append(dict(tag='F_passage',status=z['status']))
 q=read(OLD/'generated/inputs/O_TIED_ONE_1x_0_solve.json')
 z=run('V3_scheduler_regression',q,20,seed=975200100)
 assert z['status']=='SOLVED' or (z['status']=='UNKNOWN_CAP' and z['seconds']>=19.99 and z['origin_cubes_started']>27),z
 write(D/'SCHEDULER_REGRESSION.json',dict(status='PASS',output=pin(G/'outputs/V3_scheduler_regression.json'),seconds=z['seconds'],origin_cubes=z['origin_cubes_started']))
 write(D/'CONTROLS.json',dict(status='PASS',rows=rows,faults=faults,tiny=pin(D/'TINY.json'),frontend_role='Same pinned970 frontend code, owned imports, complete supplied-key latent decoding on both old full-text pilots; unknown native fulltext and supplied read/action rungs independently replayed.'))
 write(D/'SOLVER_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),sources=[pin(p) for p in sorted((ROOT/'scripts').glob('tone975_*')) if p.is_file()],binary=pin(G/'solver'),controls=pin(D/'CONTROLS.json'),pins=pin(D/'PINS.json'),pilot_generated=False,cap_menu=[60,300,900],ladder_cap_menu=[60,300,600],workers=1))
 write(D/'STAGE1.json',boundary('stage1_complete'));print('STAGE1_PASS',flush=True)
if __name__=='__main__':main()
