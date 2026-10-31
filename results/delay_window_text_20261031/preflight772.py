print('772_PREFLIGHT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import control772 as T
import validate772 as Q
def run():
 clock('precohort_final_controls_before');native();checked=[];start=time.monotonic();seen=set()
 for old in rows(G/'source_audit.jsonl'):
  separate_source(old)
  tag=old['source_tag']
  if tag in seen:continue
  seen.add(tag);arm=next(a for a,v in SPECS.items()if canon(list(v[1:]))==tag)if False else next(a for a,(_,w,d,sh,mode)in SPECS.items()if canon([w,d,sh,mode])==tag)
  new=source(old['trial'],old['index'],arm);assert digest(old)==digest(new);checked.append(dict(trial=old['trial'],source_tag=tag,object_hash=digest(new)))
 save('PRECOHORT_OPTIMIZATION.json',dict(change='Cache the unchanged source plan per BACK context, as759 caches each ordinary w. No source/key/sampler/score value changes.',checked=checked,all_identical=True,all_audit_sources_pass_global_postfork_no24=True,seconds=time.monotonic()-start))
 # Per-window and merged BACK must induce the same full equality closure.
 raw=[]
 for p in PASSAGES:
  for k in range(1,4):raw.append((OFF[p['i']]+p['start']-k,OFF[p['j']]+p['other_start']-k))
 uu=[]
 for extra in[raw,additions(3)]:
  u=R.UF()
  for a,b in BASE_MAP+extra:u.union(a,b)
  uu.append(u.components())
 assert digest(uu[0])==digest(uu[1]);save('BACK_CLOSURE_EQUIVALENCE.json',dict(per_window_hash=digest(uu[0]),merged_hash=digest(uu[1]),equal=True))
 T.rehearse();T.faults();Q.counters();s=state();s['complete']=False;seal(s)
 rep=read(D/'REPAIRS.json');rep['precohort_no_value']=[dict(issue='First control script lacked the task directory on isolated sys.path',action='Added explicit task path, marker and faulthandler; no measurement existed',launch='stage0')];rep['precohort_value_preserving_optimization']='PRECOHORT_OPTIMIZATION.json';save('REPAIRS.json',rep)
 save('PROTOCOL.json',dict(scope='synthetic only; frozen task772 owner/orchestrator prompt',stage4_wait='until771 commit on origin or12:30UTC, charged to Stage4',namespace=772000000,definitions=dict(CM='five floors;zero doubles;inclusive S2[45,95];rawbin1<=6,bin2>=8;inclusiveR[327,399],J[100,122]',CM5='CM and largest<=5',RUN5='largest<=5 and exactly-size5 count>=12',CM5F='CM5 and RUN5',NOBIN='CM without bin1/bin2',NOBIN5='NOBIN and largest<=5',NOBIN5F='NOBIN and RUN5',FS5='RUN5 and joint floors and S2 band',MF='merged_windows>=12 and closures_m>=7 and original triangle/noncommuting gates',CMm5='MF plus CM non-floor gates and largest<=5'),primary=PRIMARY,report=REPORT,specs=SPECS,labels=T.LABELS,first_match=True,run_rule='R63_B3 RUN5 above matched R63_W2 atp<.01;>=.122 restored,otherwisepartial;elseunchanged',cost_rule='matched bin1 and S2band each within3percentagepoints',main=dict(large=6144,small=3072,report=1024,null=6144,shrink_order=['report=0','small=2048','large=4096'],minimum_large=3072),planning=dict(R_CM5=.005,R_CM5F=.002,sensitivity_R_CM5F=.001,K0=.0005,null=.0002,power_gate=.8),repair_budget=dict(no_value_postcohort=2,logic_fresh_redraws=2,formatting_identical=3),no_solver=True,no_Eye_run=True,posthoc=['BACK','n5 and cut12','RUN5','12.2%','map/sites equalities','CM and frozen dials'],report_only=['Stage1','report cells','MF/CMm5','fresh K0 versus R63 table','RUN/COST','exact mask']))
 checkpoint('precohort_final_controls')
if __name__=='__main__':globals()[sys.argv[1]]()
