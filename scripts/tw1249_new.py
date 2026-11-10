"""Prospective freeze and the only conditional all-moves/T extension."""
from tw1249_campaign import *
def freeze():
 clock('stage3_new_freeze');assert read(R/'CONTROLS1249.json')['status']=='PASS';folder=G/'frozen/new';folder.mkdir(parents=True,exist_ok=True);target=folder/'tw1249_solver.py';assert not target.exists();shutil.copyfile(ROOT/'scripts/tw1249_solver.py',target)
 dump('FREEZE_new1249',dict(utc=utc(),novelty=pin(R/'NOVELTY1249.json'),controls=pin(R/'CONTROLS1249.json'),solver=[pin(target)],worker=pin(ROOT/'scripts/tw1249_worker.py'),campaign=pin(ROOT/'scripts/tw1249_campaign.py'),orchestration=pin(Path(__file__)),sources=pin(R/'SOURCES1249.json'),protocol=pin(R/'PROTOCOL1249.json'),per_case_pilot=300,per_case_full=600,selection='First complete independently verified legal key; no language scoring. All outputs sealed before grading.',nulls='Same conservative2paired isomorph-preserving shuffles; any legal null key fails.',unknown_order=read(R/'PROTOCOL1249.json')['unknown_order'],levels=[1,2,4,8,16],extension='Only if a full16cohort powers: pilot26thenfull4+2at26. Only if26powers: two freshTplants at600s, qunknown, whole text known, all26nonzero moves unknown. No gate or Eye call.',seed_rule='1249001000000+1000000+1000*k+(0pilot/100full)+i. ConditionalT1249003000000+i.',solver_parameters=dict(random_seed=1249,threads=1,max_memory_MiB=2048)))
 import z3,platform
 dump('RUNTIME1249',dict(utc=utc(),python=sys.version,z3=z3.get_version_string(),platform=platform.platform(),max_native_threads_per_worker=1,common=pin(ROOT/'scripts/tw1249_common.py')))
 checkpoint('Freeze new solver and ladder before fresh plants')
def t_pilot():
 clock('stage4_T_pilot');name='new_T_pilot';cases=[]
 for i,lang in enumerate(('EN','FI')):
  seed=1249003000000+i;p,a=model.plant(lang,seed);p.update(crib=a['plaintext'],fixed_actions={'0':a['T'][0]},cap=600);tag=name+'_plant'+str(i);ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');write(ip,p);write(ap,a);cases.append(dict(tag=tag,type='plant',language=lang,seed=seed,input=pin(ip),answer=pin(ap)))
 dump('INPUTS_'+name,dict(utc=utc(),name=name,engine='new',k=26,phase='Tpilot',cap=600,cases=cases,freeze=pin(R/'FREEZE_new1249.json')));run(name);d=grade(name);dump('STAGE4_1249',dict(utc=utc(),run=True,grade=d,no_gate_Eye=True));return d
def main():
 if not (R/'FREEZE_new1249.json').exists():freeze()
 d=ladder('new')
 if d['kstar']>=16:
  p=trial('new',26,'pilot');full=trial('new',26,'full');d['pilot_grades']['26']=p['owner'];d['full'].append(dict(k=26,owner=full['owner'],plants=4,null_readable=full['null_readable'],nulls=2,POWERED=full['POWERED']));d['kstar']=26 if full['POWERED'] else d['kstar'];dump('LADDER_new1249',d)
  if full['POWERED']:t_pilot()
  else:dump('STAGE4_1249',dict(utc=utc(),run=False,reason='All26unknown-moveKcohort unpowered; owner task prerequisite not met.',no_gate_Eye=True))
 else:dump('STAGE4_1249',dict(utc=utc(),run=False,reason='No powered16cohort; all26Kprerequisite not reached.',no_gate_Eye=True))
 checkpoint('Stage3 new ladder and conditional Stage4 disposition')
if __name__=='__main__':main()
