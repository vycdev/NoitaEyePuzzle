from study747 import *
from analysis747 import *
from screen747 import selection
from power747 import exact_caps,paired_power,necessary
import subprocess,copy,shutil
clock('stage1_preflight_before')
assert load(P/'CONTROLS.json')['status']=='PASS'
# Preserve four735 files byte-for-byte, using the committed745 authentication
# as the authority. They are evidence pins; production uses unchanged740.
old=ROOT/'results/source_budget_dose_20261030'
pins=[]
for r in load(old/'AUTHENTICATION.json')['files']:
 if '/pinned735/' in r['path']:
  src=ROOT/r['path'];assert sha(src)==r['sha256'];dst=P/src.relative_to(old);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);pins.append(pin(dst))
save('PINNED735.json',dict(status='PASS',files=pins,prior_machine_identity=pin(old/'MACHINE_IDENTITY.json')))
# Isolated original632 key call avoids that worker's own-path IO guard. No
# source packet or Eye loader is invoked. Compare actual complete key objects.
code="""const W=require('./results/action_strength_dose_v2_20261030/worker621.cjs'),P='./results/action_strength_dose_v2_20261030/reused611/vendor/results/marathon31_delayed_commit_20261030',TC=require(P+'/tc109.cjs'),C=require(P+'/core.cjs');let out=[];for(let z=0;z<8;z++){let A=z%2?30:27,t=747000700+z,b=TC.makeKey({m:16,level:3,c:.015673386,trial:t},A),core=C.key('RA12',b,t);out.push(W.key('R_8_0',core,A,t));}process.stdout.write(JSON.stringify(out));"""
env0=env();r=subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',code],cwd=ROOT,env=env0,text=True,capture_output=True,check=True)
code2="""const W=require('./results/eye_map_source_20261030/worker747.cjs'),P='./results/eye_map_source_20261030/generated/closure/vendor/results/marathon31_delayed_commit_20261030',TC=require(P+'/tc109.cjs'),C=require(P+'/core.cjs');let out=[];for(let z=0;z<8;z++){let A=z%2?30:27,t=747000700+z,b=TC.makeKey({m:16,level:3,c:.015673386,trial:t},A),core=C.key('RA12',b,t);out.push(W.key('R_8_0',core,A,t));}process.stdout.write(JSON.stringify(out));"""
r2=subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',code2],cwd=ROOT,env=env0,text=True,capture_output=True,check=True);assert json.loads(r.stdout)==json.loads(r2.stdout)
save('R80_IDENTITY.json',dict(status='PASS',complete_keys=8,original=pin(ROOT/'results/action_strength_dose_v2_20261030/worker621.cjs'),own=pin(P/'worker747.cjs')))
rows=list(stream(G/'controls/rows.jsonl'));expected=load(G/'controls/expected.json');coherent(rows,expected)
def rejected(fn):
 try:fn()
 except AssertionError:return True
 return False
assert rejected(lambda:coherent(rows[:-1],expected))
bad=copy.deepcopy(rows);bad[0]['book']['language']='fi' if bad[0]['language']=='en' else 'en';assert rejected(lambda:coherent(bad,expected))
ref={a:[r for r in rows if r['id']=='REF__'+a] for a in MACHINES}
inst=delta(ref['K0'],ref['R_6_3'],'J')
assert inst['positive']>inst['negative']
assert exact(6,0)>=.01 and exact(7,0)<.01 and exact(0,0)==1
assert paired_power(1024,0,0,'independent')==0 and necessary(1024,0,0,'nested')==0
# Every new branch/kill has run first on known references or serialized faulty
# reference cohorts. None is an inherited family-exclusion rule.
save('REFERENCE_RULE_CONTROLS.json',dict(status='PASS',J_instrument_direction=inst,reference_s0_median_J={a:statistics.median(r['J'] for r in v) for a,v in ref.items()},missing_row_rejected=True,wrong_book_language_rejected=True,exact_p_boundary_6_fail_7_pass=True,flat_instrument_rejected=True,all_labels=pin(P/'FINALIZER_REHEARSAL.json'),uniform_fail=load(P/'CONTROLS.json')['generator']['uniform_language_failure']))
exact_caps()
items={}
def add(names,kind,receipt):
 for n in names:items[n]=dict(**{'class':kind},status='DONE',receipt=receipt)
add(['fork_inequalities','union_find','source_equalities','realized_s','run_free_map_mask','source_letter_order2_language','generator_K0_equivalence','uniform_language_kill'],'VERDICT','SOURCE_AUDIT.json;GENERATOR_CONTROL.json;FAULTY_CONSUMERS.json')
add(list(FLOORS)+['lag_counts','opportunities','S2','E8','occupancy_bins','R','J','M','class_components','zero_doubles','joint','C5','CM','closure_UNKNOWN','triangle_failures'],'VERDICT','CONTROLS_TABLES.json;FINALIZER_REHEARSAL.json')
add(['whole_cohort_validator','arm_source_book_joins','exact_paired_tests','exact_rate_intervals','median_reducers','dial_selection','FAILED_CONTROL','INCOMPLETE','CONSTRUCTION_LIMITED','INSTRUMENT_WEAK','UNPOWERED','NEITHER_REACHES','K0_FAVOURED','CONTEXT_FAVOURED','NULL_REACHES','BOTH_REACH','MIXED','real_finalizer','real_renderer','repair_state_seal'],'VERDICT','FINALIZER_REHEARSAL.json;REFERENCE_RULE_CONTROLS.json;FAULTY_CONSUMERS.json')
add(['power_necessary_cap_independent_nested','whole_rule_power','allocation_forecast_shrink'],'VERDICT','NECESSARY_TEST_CAPS.json;power747.py;FINALIZER_REHEARSAL.json')
add(['raw_gap_counts','class_mean','classes_above5','floor_values','corners','E_old_one_sided','13_runs','pair_return_shares','overshoot_T','same_clock_capacity','source_divergence','language_splits','map_robustness','whole_block_bootstrap','common_block_band_2x2'],'DESCRIPTIVE','CONTROLS_TABLES.json;CAPACITY.json;FINALIZER_REHEARSAL.json;validate747.py')
save('CONTROL_CHECKLIST.json',dict(status='PASS',before_first_screen_block=True,items=items,late_descriptive=[]))
save('CONTROL_LEDGER.json',dict(controls_pass=True,complete=True,construction_limited=False,instrument_pass=True,powered=True,items=items,repairs=load(P/'REPAIRS.json')));seal_state()
save('PRE_SCREEN_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(p) for p in sorted(P.iterdir()) if p.suffix in ('.py','.cjs','.cpp') or p.name in ('INPUT.json','PROTOCOL.json','CONTROL_CHECKLIST.json','CONTROL_LEDGER.json','CONTROL_STATE_SEAL.json','PLACEMENT_TEMPLATES.json')]))
clock('stage1_checkpoint')
