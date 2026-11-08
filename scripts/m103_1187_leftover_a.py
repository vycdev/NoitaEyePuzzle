"""Owner-requested leftover(a): exposed-cache exact proof continuation.

No new model, score or input. Initial360s plus at most239s stays below the
passed600s crib-gate search budget. This is not a fresh recovery experiment.
"""
from m103_1187_models import *
from m103_1187_independent import encrypt as independent_encrypt
from m103_1187_certifier import certify
from m103_1187_stage4 import compare
from concurrent.futures import ThreadPoolExecutor
END=START+dt.timedelta(seconds=11100)
EXTRA_BUDGET=239
FIRST_CAP=180

def work(case):
 case=dict(case);case['trace']=list(case['trace']);case['extra_spent']=0.;case['extra_calls']=0;case['primary_case']=pin(G/f"outputs/eye_case_{case['name']}_{case['kind']}{case['case']}.json");ct=read(ROOT/case['input']['path'])['ciphertext'];name=case['name']
 def save():
  case['first_death']=case['hi'] if case['hi'] is not None and case['hi']==case['lo']+1 else None;case['exact']=case['first_death'] is not None or case['lo']==1027;case['bracket']=[case['lo']+1,case['hi']];write(G/f"outputs/eye_refineA_case_{name}_{case['kind']}{case['case']}.json",case)
 for serial in range(12):
  if case['hi'] is not None and case['hi']<=case['lo']+1 or case['lo']==1027:break
  cap=FIRST_CAP if serial==0 else 60
  if case['extra_spent']+cap>EXTRA_BUDGET or case['spent']+cap>600 or dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+12)>END:break
  top=case['hi'] or 1027;seen={q['horizon'] for q in case['trace'] if q.get('extra_allocation')};caps=sorted({q['horizon'] for q in case['trace'] if q['status']=='CAPPED' and case['lo']<q['horizon']<top and q['horizon'] not in seen});h=caps[0] if serial==0 and caps else (case['lo']+top)//2
  if h<=case['lo'] or h in seen:
   cuts=[case['lo']]+caps+[top];h=next(((a+b)//2 for a,b in sorted(zip(cuts,cuts[1:]),key=lambda p:-(p[1]-p[0])) if a+1<b and (a+b)//2 not in seen),None)
  if h is None:break
  tag=f"eye_refineA_{name}_{case['kind']}{case['case']}_{h}_{cap}";ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(name=name,ct=prefix(ct,h),seconds=cap,tag=tag));cr=child('scripts/m103_1187_engine.py',[ip,op],cap+8,tag);r=read(op) if op.exists() else dict(status='CAPPED');seconds=r.get('seconds',cap);case['extra_spent']+=seconds;case['spent']+=seconds;case['extra_calls']+=1;q=dict(horizon=h,cap=cap,status=r['status'],input=pin(ip),output=pin(op) if op.exists() else None,extra_allocation=True)
  if r['status']=='SAT':
   for w in r.get('witnesses',[]):assert independent_encrypt(name,w['key'],w['plaintext'])==prefix(ct,h)
   q['independent_scalar_replay']=True;case['lo']=max(case['lo'],h)
   if h==1027:q['certification']=certify(name,ct,r)
  elif r['status']=='UNSAT':case['hi']=h if case['hi'] is None else min(case['hi'],h)
  case['trace'].append(q);save()
 save();return case

def main():
 global EXTRA_BUDGET,FIRST_CAP
 clock('stage4_leftover_a_return');a1={r['name']:r for r in read(R/'A1_1187.json')};a2={r['name']:r for r in read(R/'A2_1187.json')};col={r['name']:r for r in read(R/'A2C1187.json')};names=[r['name'] for r in read(R/'A3_FINAL1187.json')['rows'] if r['verdict'] in ('RIGID','FLEXIBLE') and a1[r['name']]['verdict']=='WITNESS' and a2[r['name']]['verdict']=='PASS' and col[r['name']]['verdict']=='PASS'];names=[n for n in names if (G/f'outputs/eye_case_{n}_Eye0.json').exists()]
 available=(END-dt.datetime.now(dt.timezone.utc)).total_seconds()-60
 EXTRA_BUDGET=min(239,max(0,int(available/max(1,math.ceil(13*len(names)/2))-10)))
 FIRST_CAP=min(180,EXTRA_BUDGET)
 write(R/'LEFTOVER_A_FREEZE1187.json',dict(before_additional_calls=True,designs=names,eligibility='Resolved255-cellthresholdenginewithA1structuralwitness,A2andA2cPASS;FERMENT25hascertifiedrigidmedian145..222. Exactdeathpointsremainunknown.',purpose='Ownernew1972leftover(a),samecachedactual/controlpacketsandfrozenexactsolver;exposedproofcontinuation,nofreshgateorindependentpredictionclaim.',model=pin('scripts/m103_1187_models.py'),solver=[pin('scripts/m103_1187_engine.py'),pin('scripts/m103_1187_solver.py'),pin('scripts/m103_1187_cp.py'),pin('scripts/m103_1187_native.cpp')],controller=pin('scripts/m103_1187_leftover_a.py'),initial=pin(R/'FREEZE1187.json'),additional_per_case_seconds=EXTRA_BUDGET,total_case_seconds=600,first_point_cap=FIRST_CAP,allocation='Sameintegercapforallpopulations,computedfromremainingclockbeforethisfreeze;mustexceedold120s. Atmost239extraand600totalsolverseconds.',further_point_cap=60,all_population_caps_equal=True,selection='Firstlowestunresolvedcappedpoint,thenbinary/quarterbracketrefinement;noLMobjective.',end=END.isoformat(),raw_imports_added=0,workers=2,threads=1,original_case_outputs_immutable=True))
 checkpoint('leftover(a) frozen raised-cap proof continuation within six-hundred-second total case budget')
 if not names or FIRST_CAP<=120:
  write(R/'LEFTOVER_A1187.json',dict(names=names,comparisons=[],status='EMPTY_OR_TIME_LIMIT',raw_imports_added=0));return
 rows=read(R/'EYE_CONTROL_SEAL1187.json')['rows'];cases=[read(G/f"outputs/eye_case_{n}_{r['kind']}{r['case']}.json") for n in names for r in rows]
 with ThreadPoolExecutor(max_workers=2) as pool:done=list(pool.map(work,cases))
 write(R/'LEFTOVER_A1187.json',dict(names=names,comparisons=[compare(done,n) for n in names],additional_calls=sum(x['extra_calls'] for x in done),all_total_case_seconds_le600=all(x['spent']<=600 for x in done),raw_imports_added=0,case_files=[pin(G/f"outputs/eye_refineA_case_{c['name']}_{c['kind']}{c['case']}.json") for c in done],originals_preserved=True))
 write(R/'EYE_LEFTOVER_A_PAYLOAD_PINS1187.json',dict(files=[pin(p) for folder in ('inputs','outputs','logs') for p in sorted((G/folder).glob('eye_refineA*')) if p.is_file()],hashed_inside_Stage4_return=True,imports_added=0));clock('stage4_leftover_a_complete');checkpoint('leftover(a) exact Eye/control proof-refinement rank intervals and sealed payloads')
if __name__=='__main__':main()
