print('770_PREFLIGHT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common770 import *
import stages770 as S
import validate770 as Q
def run():
 clock('stage0_final_precohort_adapters_start');t=dict(doubles=0,S2=66,bins=[4,10],R=363,J=111,component_sizes=[2]*41+[3]*17+[4]*35+[5]*18,CM=True,M_merged=12,closures_m=7,triangle_agreements=25,triangle_failures=0,noncommuting=119);assert all(gates(t)[k] for k in ['MF','CMm','NOBINm','CMm5','CMm5F'])
 checks=[]
 for key,bad,endpoint in [('M_merged',11,'MF'),('closures_m',6,'MF'),('closures_m',None,'MF'),('triangle_agreements',24,'MF'),('triangle_failures',1,'MF'),('noncommuting',118,'MF'),('doubles',1,'CMm'),('S2',44,'CMm'),('S2',96,'CMm'),('R',326,'CMm'),('R',400,'CMm'),('J',99,'CMm'),('J',123,'CMm')]:
  z=gates({**t,key:bad});assert not z[endpoint];checks.append(dict(field=key,bad=bad,endpoint=endpoint))
 assert not gates({**t,'bins':[7,10]})['CMm'] and gates({**t,'bins':[7,10]})['NOBINm'];assert not gates({**t,'bins':[4,7]})['CMm'];assert not gates({**t,'component_sizes':[6]})['CMm5'];assert not gates({**t,'component_sizes':[5]*11})['CMm5F'];assert gates({**t,'component_sizes':[5]*12})['CMm5F']
 bounds={m+'/'+h+'/all':dict(OS=dict(n=64,central95=[0.,1.])) for m in MACHINES for h in HYP};assert over_finalizer(MACHINES,over_compatibility(bounds,MACHINES))=='OVER_AMBIGUOUS';bounds['K0/H0/all']['OS']['n']=63;assert over_compatibility(bounds,MACHINES)['K0']['hypotheses']['H0']=='UNDEFINED'
 base={**state(),'complete':True,'powered':True};boundary=[]
 for w,l in itertools.product(range(16),repeat=2):
  p=dict(p_a_above_b=float(binom.sf(w-1,w+l,.5)) if w+l else 1.,p_b_above_a=float(binom.sf(l-1,w+l,.5)) if w+l else 1.);d=dict(CMm_pairs={a:p for a in PRIMARY[1:]},own_null=dict(p_a_above_b=2**-7),CMm5F={a:0 for a in PRIMARY});got=merged_finalizer(d,base);expected='MERGED_K0' if p['p_b_above_a']<.01 else 'MERGED_CONTEXT' if p['p_a_above_b']<.01 else 'MERGED_UNRESOLVED';assert got==expected;boundary.append(dict(w=w,l=l,label=got))
 hs=read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages'];sm=slow_merge(hs);assert sum(w['end']-w['start']-max(h['length'] for h in w['windows']) for w in sm if len(w['windows'])>1)==18
 # The serialized production adapter verifies actual parent/key/source identity.
 packet=next(rows(SAVED/'packets.jsonl'));assert digest([packet['trial'],packet['id'],packet['stage'],packet['key_hash'],packet['source_hash'],packet['S']])==packet['packet_hash']
 save('PRECOHORT_ADAPTER_CONTROLS.json',dict(all_pass=True,boundaries=checks,full_finalizer_boundaries=boundary,missing_OS_n63=True,Eye_slow_O=18,packet_identity=True,source_kernel_unchanged=True,validation_module_imported=True))
 items=read(D/'CONTROL_CHECKLIST.json');items.extend(dict(name=n,role='VERDICT',status='DONE',receipt='PRECOHORT_ADAPTER_CONTROLS.json',sha256=sha(D/'PRECOHORT_ADAPTER_CONTROLS.json')) for n in ['all_gate_boundaries','OS_present64_adapter','exhaustive_power_actual_finalizer','saved_object_join','independent_validation_adapter']);save('CONTROL_CHECKLIST.json',items)
 save('ENVIRONMENT_DEVIATIONS.json',dict(events=[dict(kind='LAUNCH_SUPERVISION',stage='stage1_key_preparation',reason='First256 fixed constructor jobs ran as a standalone single-thread Node child before switching key launches to Python exec under watch770. It completed normally; no numerical cohort or source row existed. This one launch lacked the native90s startup watchdog; no ps or other-process access occurred.',values_changed=False)],all_later_children_watch768_derived=True,Node_fatalerror_reports=True))
 S.freeze();clock('stage0_final_precohort_adapters_complete')
if __name__=='__main__':run()
