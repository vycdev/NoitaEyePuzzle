"""One prospective ACTDEC improvement round; paired development replay only."""
import inspect
import ad1238_run as base
from ad1238_run import *
source=inspect.getsource(base.batch).replace("else G/'solver'","else G/'solver_r1'")
assert source!=inspect.getsource(base.batch);exec(compile(source,__file__+':batch_r1','exec'),base.__dict__)

def controls_r1():
 clock('stage1_improvement_controls');rows=[];faults=[]
 for j,c in enumerate(read(R/'ENGINE_CONTROLS1238.json')['rows']):
  name=c['name'];case=j%2;tag=name+'_'+str(case);a=read(ROOT/'generated/m111_1233/answers'/(tag+'.json'));ct=read(ROOT/'generated/m111_1233/inputs'/(tag+'.json'))['ct'];m=re.search(r'KLEIN(\d)',name);law=int(m[1])if m else(1 if name.endswith('DIGRAPH')else 0);e=dict(ct=ct,sigma=a['sigma'],law=law,kind=name.split('_')[-1],language='EN',label='r1_control_'+str(j));r=base.batch([e],30,variant=1)[0];assert r['status']=='SAT'and r['latent']==a['latent']and r['plaintext']==a['plaintext']and r['sigma']==a['sigma'];rows.append(dict(case=j,exact_agreement=True,output=r['output'],seconds=r['native_seconds']))
  if j<4:
   bad=[row.copy()for row in ct];bad[1][0]=(bad[0][0]+1)%83;r=base.batch([dict(e,ct=bad,label='r1_fault_'+str(j))],30,variant=1)[0];assert r['status']=='UNSAT';faults.append(dict(case=j,status='UNSAT',output=r['output']))
 dump('IMPROVEMENT_CONTROLS1238',dict(utc=utc(),known_packets=28,rows=rows,faults=faults,regin=pin(R/'REGIN_CHECKS1238.json')));checkpoint('stage1 improved engine28 replay controls4faults and200 exhaustive Hall checks')

def freeze_r1():
 clock('stage1_improvement_freeze');pushed('LADDER1238');pushed('IMPROVEMENT_CONTROLS1238');sp=read(R/'LADDER1238.json');below=[r for r in sp['summary']if r['rung']in('9','5','0','C12')];assert not any(r['powered']for r in below)
 dump('IMPROVEMENT_FREEZE1238',dict(utc=utc(),baseline=pin(R/'LADDER1238.json'),baseline_protocol=pin(R/'LADDER_FREEZE1238.json'),rung='0',cases=pin(G/'cases.json'),source=[pin(ROOT/'scripts'/p)for p in('ad1238_solver_r1.cpp','ad1238_make_r1.py','ad1238_r1.py')],binary=pin(G/'solver_r1'),language=pin(R/'LANGUAGE1238.json'),budget=300,workers=2,change='Eagerly advance every logically forced frontier, including shared known classes and unique legal symbols. Branch by new inner-class assignment. Full all-different generalized arc consistency by exact matching and alternating-cycle SCCs. Beam widths512/2048/8192, same15/30/55percent restarts and unchanged legal law.',success='Same prospective frozen strict globalx/y/zKlein rule and1007/1027 threshold; also report raw98% and full legal equivalent-key replay separately. No retroactive expansion of accepted equivalence in this run.',pairing='Exactly the six development packets, already evaluated atbaseline. One rerun atlowestfailingrung0; no fresh-case or owner-gate credit from this paired comparison.',stage_end=(START+dt.timedelta(minutes=100)).isoformat()));checkpoint('stage1 freeze one improvement on lowest failing rung0')

def improve():
 pushed('IMPROVEMENT_FREEZE1238');clock('stage1_improvement_start');readability_prepare();cases=read(G/'cases.json');outputs=base.run_cases(cases,300,'0',variant=1,deadline=START+dt.timedelta(minutes=98));dump('IMPROVEMENT_SEAL1238',dict(utc=utc(),outputs=outputs));checkpoint('stage1 seal improved ciphertext-only outputs');rows=[base.grade(c)for c in outputs];summary=base.summarize(rows);dump('IMPROVEMENT1238',dict(utc=utc(),rows=rows,summary=summary,gate_credit=0,elapsed=clock('stage1_complete')));checkpoint('stage1 improved ciphertext-only grades and checkpoint');print('IMPROVEMENT',summary,flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
