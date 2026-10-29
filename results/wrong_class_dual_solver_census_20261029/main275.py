#!/usr/bin/env python3
import json,hashlib,datetime,time,sys,os
import ortools,pysat
from model235 import HERE,SRC
from routes275 import process,audit,g
from aggregate275 import aggregate,render
IDS=[223001000,223001001,223001002,223001003]; now=lambda:datetime.datetime.now(datetime.timezone.utc);deadline=datetime.datetime(2026,10,29,23,40,3,tzinfo=datetime.timezone.utc)
def write(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n');os.replace(t,p)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
required=['CHECKPOINT_AUTH.json','CHECKPOINT_TINY.json','CHECKPOINT_FULL.json','SAT_TINY_CONTROLS.json','SAT_FULL_PILOT.json','MECHANICAL.json','TINY275.json','SYMMETRY275.json','RUP_CHECKER_CONTROLS.json','DOMAINS275.json','BARRIERS275.json','ROUTE_CONTROLS275.json','CP_FIXED_PILOT_RESULT275.json','KNOWN_PILOT_COMPARISON275.json','PRODUCTION_CP_PILOT275.json','PROCESS_CONTROLS275.json'];assert all((HERE/x).is_file() for x in required)
# Corrected after the invalidated early start: require the exact catalogued-class gate.
known=json.loads((HERE/'CP_FIXED_PILOT_RESULT275.json').read_text());assert known['known_class_found'] and known['zero_infeasible'] and all(t<60 for t in known['solver_seconds']);sat_known=json.loads((HERE/'KNOWN_PILOT_COMPARISON275.json').read_text());assert sat_known['sat']>0;prod=json.loads((HERE/'PRODUCTION_CP_PILOT275.json').read_text());assert prod['known_class_found_unhinted'] and all(x['solver_seconds']<60 for x in prod['results'])
bar=json.loads((HERE/'BARRIERS275.json').read_text());assert all(bar['tests'].values());assert [x['audit']['status'] for x in bar['pilot']]==['WITNESS','WITNESS','UNSAT_UNVERIFIED','CERTIFIED_ZERO'];assert all(x['solver_seconds']<60 for x in bar['pilot']);assert bar['pilot'][3]['audit']['checker_seconds']<60
remaining=(deadline-now()).total_seconds();assert remaining>7200+1800+400,remaining
files=['model235.py','sat235.py','cp275.py','worker275.py','routes275.py','aggregate275.py','main275.py','rup235.cpp','tiny275.py','barriers275.py','symmetry275.py','route_controls275.py','process_controls275.py','production_cp_controls275.py','cp_fixed_pilot275.py'];freeze={'utc':now().isoformat(),'start_utc':'2026-10-29T19:40:03Z','awake_limit_seconds':14400,'publication_reserve_seconds':1800,'remaining_at_freeze_seconds':remaining,'forecast_seconds':9400,'cases':IDS,'order':'ascending, CP-SAT then CaDiCaL','solver_seconds_per_case_backend':900,'budget_change':'queue 100 specified 1800; this task specifies 900, not 1800','proof_check_seconds':60,'threads':1,'cp_seed':27509,'cp_branching':'fixed action order, select maximum','sat':'python-sat CaDiCaL 195 default','scope':'fixed S, readers, identity deck, planted equality class blocked; no source or language','symmetry':'none','dependencies':{'python':sys.version,'ortools':ortools.__version__,'python_sat':pysat.__version__},'source_sha256':{f:sha(HERE/f) for f in files},'input_pin_sha256':sha(HERE/'INPUT_PINS.json'),'barrier_sha256':{f:sha(HERE/f) for f in required}}
write(HERE/'FREEZE275.json',freeze);rows=[]
for case in IDS:
 for backend in ('cp','sat'):
  if (deadline-now()).total_seconds()<1800:raise RuntimeError('publication reserve reached')
  print(f'{now().isoformat()} start {case} {backend}',flush=True)
  z=process(case,backend,900);v=audit(case,backend,z);row={'case':case,'backend':backend,'receipt':z,'initial_audit':v};rows.append(row)
  write(g/'closed_case_table.json',rows);write(HERE/'CHECKPOINT275.json',{'utc':now().isoformat(),'completed':len(rows),'expected':8,'last_case':case,'last_backend':backend,'status':v['status']});print(f'{now().isoformat()} end {case} {backend} {v["status"]}',flush=True)
assert len(rows)==8
# Seal full closed table before any numerical historical comparison.
seal={'utc':now().isoformat(),'closed_table_sha256':sha(g/'closed_case_table.json'),'cases':len(rows),'inputs_pins':freeze['input_pin_sha256']};write(HERE/'SEAL275.json',seal)
result=aggregate(rows,IDS);write(HERE/'CENSUS275.json',{'seal_sha256':sha(HERE/'SEAL275.json'),'rows':result});(HERE/'CENSUS275.txt').write_text(render(result));print('SEALED AND REAGGREGATED',flush=True)
