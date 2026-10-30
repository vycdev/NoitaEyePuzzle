"""One owned serial cohort; full frozen functions, no old drivers/finalizer."""
from common import *
import os
try:os.nice(10)
except PermissionError:pass
import numpy as np,pickle
import solver_v3 as S
from audit_objective import objective
import learn

AUDITS=[]
def audited_fit(X,y,penalty,soft=False):
 m=S.fit(X,y,penalty,soft);value,gradient=objective(m,X,y)
 gap=abs(value-m['certificate']['objective'])
 assert gradient<=1e-8 and gap<=1e-8,(gradient,gap)
 AUDITS.append(dict(kind='soft' if soft else 'logistic',gradient=gradient,objective_gap=gap))
 return m
learn.fit_log=lambda X,y,p:audited_fit(X,y,p)
learn.fit_soft=lambda X,y,p:audited_fit(X,y,p,True)
from main_v2 import train_bundle,evaluate_test,calibrate_tables,MAIN_SETS,PAIRS
import main_v2
from study import extract,pair
from saved_vector import *
from scipy.stats import rankdata


def check_pins():
 for q in read_json(CODE/'INPUT_PINS.json')['files']:assert pin(q['path'])==q,q['path']
 for q in read_json(CODE/'CODE_FREEZE.json')['files']:assert pin(q['path'])==q,q['path']

def draw(name,base,n):
 clock(name+' before generation');check_pins()
 jobs=[dict(id=a,trial=t) for t in balanced(base,n) for a in ARMS+['K0-independent']]
 src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n')
 seconds=min(3600,clock(name+' worker start')['remaining_seconds']-1800)
 with (G/(name+'.log')).open('x') as f:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(CODE/'worker.cjs'),str(src),str(dst),str(time.time()+seconds)],env=env(),cwd=ROOT,stdout=f,stderr=f,check=True,timeout=seconds)
 data=extract(dst,name,omissions=True);validate_groups(data['meta'],n)
 assert data['X'].shape==(n*8,189) and data['drops'].shape==(n*8,9,189)
 assert np.all(np.isfinite(data['X'])) and np.all(np.isfinite(data['drops']))
 clock(name+' full/omission physical extraction checkpoint');return data

def witness_audit(train,test):
 assert not set(q['trial'] for q in train['meta'])&set(q['trial'] for q in test['meta'])
 intersections={k:len(set(q[k] for q in train['meta'])&set(q[k] for q in test['meta'])) for k in ['source_hash','key_hash']}
 assert not any(intersections.values()),intersections
 counts=dict(groups=0,matched_core_checks=0,independent_checks=0)
 for name in ['train','test']:
  pp=list(rows(G/(name+'_packets.jsonl')));by={(q['trial'],q['id']):q for q in pp}
  for g in sorted(set(q['trial'] for q in pp)):
   assert len({by[g,a]['source_hash'] for a in ARMS if a!='TB3-S90'})==1
   for a in ['LF4','LF3']:
    assert all(by[g,'K0']['key'][t]==by[g,a]['key'][t] for t in ['actions','deck','read','S','regionF','regionN']);counts['matched_core_checks']+=1
   assert by[g,'TB3']['key']==by[g,'TB3-S90']['key']
   assert by[g,'K0']['source_hash']!=by[g,'K0-independent']['source_hash']
   assert by[g,'K0']['key_hash']!=by[g,'K0-independent']['key_hash'];counts['independent_checks']+=1;counts['groups']+=1
 return dict(**counts,train_test_hash_intersections=intersections,physical_packets_replayed=1536,physical_characters=1536*1027)

def omission_calibration(b,test):
 keep=np.array([q['id'] in ARMS for q in test['meta']]);y=np.array([ARMS.index(q['id']) for q in test['meta'] if q['id'] in ARMS]);out=[]
 for d in range(9):
  row=dict(message=__import__('features').NAMES[d],reliability={},true_arm_probability={},matched_reference_typicality={})
  for s in ['out','all']:
   m=b['soft'][s];p=learn.probability(learn.logits(m['model'],test['drops'][:,d][:,MAIN_SETS[s]]),m['T'])
   row['reliability'][s]=learn.reliability(y,p[keep]);row['true_arm_probability'][s]={a:float(p[np.array([q['id']==a for q in test['meta']]),ARMS.index(a)].mean()) for a in ARMS}
   row['matched_reference_typicality'][s]={}
   for a in ARMS:
    ref=b['typical'][str(d)][s][a]['reference'];t=np.array([1-(np.sum(ref<x)+.5*np.sum(ref==x)+.5)/(len(ref)+1) for x in ref])
    row['matched_reference_typicality'][s][a]=dict(n=len(ref),min=float(min(t)),median=float(np.median(t)),max=float(max(t)),fraction_below05=float(np.mean(t<.05)),tied_distances=int(len(ref)-len(set(ref))))
  out.append(row)
 return out

def run(cohort,train_base,test_base,boot):
 started=time.monotonic();G.mkdir(parents=True,exist_ok=False);clock(cohort+' before complete cohort');check_pins()
 S.context(cohort=cohort)
 train=draw('train',train_base,128)
 clock(cohort+' before frozen grid refit');bundle=train_bundle(train)
 assert len(AUDITS)==4662,len(AUDITS)
 export(bundle,G/'models_frozen.pkl')
 save('CLASSIFIERS_FROZEN.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),model=pin(G/'models_frozen.pkl'),train_groups=128,train_base=train_base,test_generated=False,fit_calls=len(AUDITS)))
 clock(cohort+' model serialized checkpoint')
 test=draw('test',test_base,64);physical=witness_audit(train,test)
 # Redirect only the embedded bootstrap namespace; identical bootstrap algorithm.
 main_v2.bootstrap=lambda y,p,g,seed=0,B=2000:learn.bootstrap(y,p,g,seed=boot,B=B)
 tables,cal=evaluate_test(bundle,test)
 raw=dict(heldout=tables,test_reliability=cal,training_softmax_CV=bundle['soft_cv'])
 main=calibrate_tables(raw,read_json(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029/MAIN_NULL.json')))
 bundle['heldout']=main['heldout'];export(bundle,G/'final_models.pkl');bundle=reload(G/'final_models.pkl')
 neg={s:main['heldout']['K0/K0-independent'][s]['logistic']['AUC'] for s in ['out','all']};pos={s:main['heldout']['K0/FA16'][s]['logistic']['AUC'] for s in ['out','all']}
 null=read_json(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029/MAIN_NULL.json'));q95={s:float(np.quantile([z[s]['logistic'] for z in null['values']],.95)) for s in ['out','all']}
 controls={'pass':bool(neg['all']<=q95['all'] and pos['all']>=.90),'negative_AUC':neg,'positive_AUC':pos,'reference_null95':q95}
 # All parameters, references, controls and flags sealed before saved-vector application.
 save('PRE_VECTOR_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),model=pin(G/'final_models.pkl'),controls=controls,separable_pairs=main['separable_pairs'],full_and_all9_omission_refs_frozen=True,raw_eye_reads=0))
 clock(cohort+' controls/references frozen checkpoint')
 rank_checks=0
 for key,ss in bundle['pair_models'].items():
  for s,mm in ss.items():
   X,y,g=pair(test,*key.split('/'),MAIN_SETS[s])
   for kind,m in mm.items():
    p=learn.predict(m,X);n1=sum(y);n0=len(y)-n1;u=(sum(rankdata(p)[y==1])-n1*(n1+1)/2)/(n1*n0)
    assert u==main['heldout'][key][s][kind]['AUC'];rank_checks+=1
 omissions=omission_calibration(bundle,test)
 eye=evaluate(read_json(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029/EYE_READ.json'))['full']['features'],bundle)
 independent=evaluate(read_json(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029/EYE_READ.json'))['full']['features'],bundle,independent=True)
 arithmetic=compare(eye,independent,1e-8)
 certs=list(rows(G/'fit_certificates.jsonl'));assert len(certs)==4662 and all(c['max_abs_gradient']<=1e-8 for c in certs)
 result=dict(cohort=cohort,selectors=dict(train_base=train_base,test_base=test_base,bootstrap_base=boot),pilot_excluded=cohort=='pilot',eye=eye,eye_LOMO_availability=lomo_table(cohort),controls=controls,main=main,synthetic_omission_calibration=omissions,physical_audit=physical,prediction_arithmetic=arithmetic,fits=dict(complete_numerical=4662,failed=0,final_pair_models=264,final_softmax=2,independent_objective_checks=len(AUDITS),max_certificate_gradient=max(c['max_abs_gradient'] for c in certs),max_independent_gradient=max(a['gradient'] for a in AUDITS),max_objective_gap=max(a['objective_gap'] for a in AUDITS),independent_rank_AUC_checks=rank_checks),null_reference='346 fixed127 replicate MAIN_NULL; conditional reference-based separability only; not independently calibrated new pvalues')
 write_products(O,result)
 save('COMPLETE.json',dict(status='COMPLETE',elapsed_seconds=time.monotonic()-started,result=pin(O/'RESULT.json'),report=pin(O/'REPORT.md')))
 clock(cohort+' complete checkpoint')
if __name__=='__main__':run(sys.argv[1],*map(int,sys.argv[2:]))
