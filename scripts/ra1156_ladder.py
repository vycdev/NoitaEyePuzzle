"""Exact bank-eliminated puzzle ladder; output seal precedes answer grading."""
from ra1156_solver import *
from ra1156_admin import before,bounded
from ra1156_sources import TREE
from ra1156_language import name
RUNGS=['K2','R1_49','R1_24','R1_12','R2']
OPEN_EQ=[(i,0,j,0,f) for i,j,f in TREE]

def cribs(case):
 # Preparation only: solver workers never open the answer/key file.
 pt=read(G/f'answers/plant_{case}.json')['plaintext']
 for rung in RUNGS[:-1]:
  k=1027 if rung=='K2' else int(rung.split('_')[1]);q=[[a if t<k else -1 for t,a in enumerate(r)] for r in pt];write(G/f'inputs/crib_{case}_{rung}.json',q)

def worker(case,rung,kind,cap,prefix='pilot'):
 case=int(case);cap=float(cap);tag='' if prefix=='pilot' else 'gate_';ct=read(G/f'inputs/{tag}{kind}_{case}.json')['ciphertext']
 pt=None if rung=='R2' else read(G/f'inputs/crib_{case}_{rung}.json')
 o=solve(ct,pt=pt,equalities=OPEN_EQ if rung=='R2' else (),cap=max(.01,cap-10))
 if o['status']=='SAT':
  if rung!='K2':o=name(o,pt)
  assert independent(CL,o['key'],o['plaintext'])==ct==literal(CL,o['key'],o['plaintext'])
  from ra1156_readability import assess
  o['A27_v3']=assess(o['plaintext']);o['residual_equivalence_certificate']='Returned complete legal key independently re-encrypts every ciphertext cell.'
 write(G/f'outputs/{prefix}_{kind}_{case}_{rung}.json',o)

def invoke(case,rung,kind,cap,prefix='pilot'):
 p=G/f'outputs/{prefix}_{kind}_{case}_{rung}.json';call=bounded('ra1156_ladder.py',['worker',str(case),rung,kind,str(cap),prefix],seconds=cap)
 if call['status']=='CAPPED':write(p,dict(status='UNKNOWN',execution_status='CAPPED',reason='FOREGROUND_OUTER_CAP',seconds=call['seconds']))
 else:assert call['status']=='DONE',call
 o=read(p);return dict(case=case,rung=rung,kind=kind,status=o['status'],seconds=o['seconds'],outer_seconds=call['seconds'],output=pin(p),cap=cap)

def grade(rows,prefix='pilot'):
 out=[]
 for row in rows:
  o=read(ROOT/row['output']['path']);r=row.copy();r['FULL_POWERED']=False
  if o['status']=='SAT':
   if r['kind']=='plant':
    tag='' if prefix=='pilot' else 'gate_';ans=read(G/f'answers/{tag}plant_{r["case"]}.json');correct=sum(a==b for p,q in zip(o['plaintext'],ans['plaintext']) for a,b in zip(p,q));r.update(correct=correct,total=1027,exact_reencrypts=o['exact_reencrypts'],certified_residual_equivalence=True,FULL_POWERED=correct>=1007 and o['exact_reencrypts'])
   r['readable']=o['A27_v3']['accepted_v3'];r['A27_v3']=o['A27_v3']
  out.append(r)
 return out

def run():
 before('stage2_ladder')
 write(R/'LADDER_PROTOCOL1156.json',dict(status='FROZEN_BEFORE_SOLVING',rungs=RUNGS,plants=[1156100000,1156100001],nulls=[1156150000,1156150001],source=pin(ROOT/'scripts/ra1156_sources.py'),solver=pin(ROOT/'scripts/ra1156_solver.py'),worker=pin(Path(__file__)),naming=pin(R/'NAMING_MODEL1156.json'),phase=pin(R/'PHASE_PILOT1156.json'),statistical_dials_used=False,phase_note='Exact necessary equal-phase domains remain legal deductions even when the statistical phase pilot is weak.',budgets=dict(per_ladder_call=300,R2_plant0=600,internal_watchdog_reserve=10),first_plant_wall='For each rung, solve plant0 and null0; if plant0 caps or misses owner98% rule, skip plant1/null1 for that rung. Continue to next declared rung. Null must settle unreadable for FULL_POWERED. No planted key hints.',success='>=1007/1027correct plus legal complete-key reencryption certifies every residual; two pilot plants and both settled unreadable nulls needed for FULL_POWERED. K2 is supplied-plaintext feasibility, not blind recovery.',R1='49/24/12 known plaintext characters per body, all remaining cells latent. R2 has only plaintext opening equalities and SUPPORT27. No supplied bank, naming, wiring or dials.'))
 for case in range(2):cribs(case)
 checkpoint('stage2 freeze bank eliminated exact ladder and call caps')
 rows=[];results=[]
 for rung in RUNGS:
  rungrows=[]
  for case in range(2):
   cap=600 if rung=='R2' and case==0 else 300
   r=invoke(case,rung,'plant',cap);nr=invoke(case,rung,'null',300);rows.extend([r,nr]);rungrows.extend([r,nr])
   write(R/'LADDER_OUTPUT_SEAL1156.json',dict(status='SEALED_BEFORE_CURRENT_RUNG_GRADE',rows=rows))
   gr=grade([r,nr]);write(R/'LADDER_PROGRESS1156.json',dict(rows=grade(rows)))
   if not gr[0]['FULL_POWERED']:break
  gr=grade(rungrows);ps=[r for r in gr if r['kind']=='plant'];ns=[r for r in gr if r['kind']=='null'];power=len(ps)==2 and all(r['FULL_POWERED'] for r in ps) and len(ns)==2 and all(r['status']=='UNSAT' or (r['status']=='SAT' and not r.get('readable')) for r in ns)
  results.append(dict(rung=rung,status='FULL_POWERED' if power else 'WALL',solved=sum(r['FULL_POWERED'] for r in ps),attempted=len(ps),plants=ps,nulls=ns))
  write(R/'LADDER1156.json',dict(status='IN_PROGRESS',rungs=results,rows=grade(rows)))
  checkpoint('stage2 '+rung+' solved or priced wall')
 ls=[int(r['rung'].split('_')[1]) for r in results if r['rung'].startswith('R1_') and r['status']=='FULL_POWERED'];r2=results[-1]['status']=='FULL_POWERED'
 write(R/'LADDER1156.json',dict(status='COMPLETE',rungs=results,rows=grade(rows),L_star=0 if r2 else min(ls) if ls else None,R2_FULL_POWERED=r2,return_path_stretch='Only if K2 powers and time remains after primary task.'))
 before('stage2_complete');checkpoint('stage2 complete correct counts residual certificates and shortest powered rung')

def gate_make(case):
 from ra1156_sources import packet
 from ra1156_nulls import make as nullmake
 case=int(case);book=read(R/'SOURCES1156.json')['books'][4+case];seed=1156400000+case;src=packet('A27',book['book'],seed);pt=src['plaintext'];key=draw_key(CL,seed);ct=independent(CL,key,pt);nc,cert=nullmake(ct,1156450000+case);assert nc is not None,cert
 write(G/f'inputs/gate_plant_{case}.json',dict(ciphertext=ct,seed=seed));write(G/f'inputs/gate_null_{case}.json',dict(ciphertext=nc,seed=1156450000+case));write(G/f'answers/gate_plant_{case}.json',dict(plaintext=pt,key=key,source=src));write(G/f'inputs/gate_seal_{case}.json',dict(plant=pin(G/f'inputs/gate_plant_{case}.json'),null=pin(G/f'inputs/gate_null_{case}.json'),answer=pin(G/f'answers/gate_plant_{case}.json'),null_certificate=cert))

def gate():
 before('stage3_gate');lad=read(R/'LADDER1156.json')
 if not lad['R2_FULL_POWERED']:
  r2=next(r for r in lad['rungs'] if r['rung']=='R2');observed=any(r['status']=='UNKNOWN' and r['outer_seconds']<=10*r['cap'] for r in r2['plants'])
  write(R/'OWNER_GATE1156.json',dict(status='NOT_RUN_R2_NOT_FULL_POWERED',gate_cases_generated=0,Eye_decodes_authorized=0,REQUEST_DRAFT_1156_READY=observed,reason='R2pilot is not FULL_POWERED; fresh gate seeds remain unused.'))
  if observed:write(R/'REQUEST_DRAFT_1156_READY.json',dict(status='DRAFT_ONLY_NOT_EXECUTED',model=CL,solver=pin(ROOT/'scripts/ra1156_solver.py'),source=pin(ROOT/'scripts/ra1156_sources.py'),observed_R2=r2,proposed_next='Profile eliminated-bank glyph-domain propagation on a fresh supplied-dial synthetic plant; do not spend a longer Eye fit without owner gate.',maximum_followup_cap_seconds=6000,owner_gate_unchanged=True))
 else:
  write(R/'GATE_FREEZE1156.json',dict(status='FROZEN_BEFORE_CASE_GENERATION',model=CL,solver=pin(ROOT/'scripts/ra1156_solver.py'),worker=pin(Path(__file__)),source=pin(ROOT/'scripts/ra1156_sources.py'),naming=pin(R/'NAMING_MODEL1156.json'),plants=list(range(1156400000,1156400004)),nulls=list(range(1156450000,1156450004)),call_cap=300,rung='R2',success='>=3/4with>=1007/1027correct, all residuals ciphertext-equivalent under returned legal complete key; exact every-cell reencryption; all matched nulls settled and unreadable; seal all8outputs before answer reveal.',null_law=pin(ROOT/'scripts/ra1156_nulls.py')))
  checkpoint('stage3 freeze owner gate before fresh generation')
  for i in range(4):
   c=bounded('ra1156_ladder.py',['gate_make',str(i)]);assert c['status']=='DONE',c
  write(R/'GATE_INPUT_SEAL1156.json',dict(rows=[read(G/f'inputs/gate_seal_{i}.json') for i in range(4)]));checkpoint('stage3 seal fresh gate inputs')
  rows=[invoke(i,'R2',kind,300,'gate') for i in range(4) for kind in ['plant','null']]
  write(R/'GATE_OUTPUT_SEAL1156.json',dict(status='SEALED_ALL8_BEFORE_ANSWER_REVEAL',rows=rows));checkpoint('stage3 seal all gate outputs before grading')
  gr=grade(rows,'gate');ps=[r for r in gr if r['kind']=='plant'];ns=[r for r in gr if r['kind']=='null'];passed=sum(r['FULL_POWERED'] for r in ps)>=3 and all(r['status']=='UNSAT' or (r['status']=='SAT' and not r['readable']) for r in ns)
  write(R/'OWNER_GATE1156.json',dict(status='PASS' if passed else 'FAIL',rows=gr,passed_plants=sum(r['FULL_POWERED'] for r in ps),gate_cases_generated=4,Eye_decodes_authorized=int(passed),REQUEST_DRAFT_1156_READY=False))
 before('stage3_complete');checkpoint('stage3 owner gate disposition and conditional request draft')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
