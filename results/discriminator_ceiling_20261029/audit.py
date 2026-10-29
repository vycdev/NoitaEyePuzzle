"""Read-only audit of closed pilot; no new packet draws or learner fitting."""
from common import *
from features import NAMES_FEATURES,BLOCKS
from learn import folds
from scipy.stats import rankdata
from collections import Counter
import numpy as np,pickle
def main():
 clock('Closeout before closed-pilot audit');protocol=load('PILOT_PROTOCOL.json')
 for q in protocol['code']:assert pin(q['path'])==q
 for q in load('FEATURE_SEAL.json')['files']:assert pin(q['path'])==q
 with (G/'pilot_features.pkl').open('rb') as f:data=pickle.load(f)
 raw=list(rows(G/'pilot_packets.jsonl'));meta=data['meta'];groups=sorted(set(q['trial'] for q in meta));assert len(groups)==32
 arm_counts=Counter(q['id'] for q in meta);assert len(arm_counts)==8 and set(arm_counts.values())=={32}
 f=folds(np.array([q['trial'] for q in meta]));balance={}
 for k in range(4):
  qs=[q for q,v in zip(meta,f) if v==k];balance[str(k)]={lang:len({q['trial'] for q in qs if q['language']==lang}) for lang in ['en','fi']}
  assert balance[str(k)]==dict(en=4,fi=4)
  train={q['trial'] for q,v in zip(meta,f) if v!=k};test={q['trial'] for q in qs};assert not train&test
 by={(q['trial'],q['id']):q for q in raw};match=independent=0
 for g in groups:
  assert len({by[g,a]['source_hash'] for a in ARMS if a!='TB3-S90'})==1
  assert by[g,'K0']['source_hash']!=by[g,'K0-independent']['source_hash']
  assert by[g,'K0']['key_hash']!=by[g,'K0-independent']['key_hash'];independent+=1
  base=by[g,'K0']['key']
  for a in ['LF4','LF3']:
   other=by[g,a]['key'];assert all(base[t]==other[t] for t in ['actions','deck','read','S','regionF','regionN']);match+=1
  assert by[g,'TB3']['key']==by[g,'TB3-S90']['key']
 checks=[];pilot=load('PILOT.json')
 for pair,sets in pilot['results'].items():
  a,b=pair.split('/');ix=[i for i,q in enumerate(meta) if q['id'] in [a,b]];y=np.array([int(meta[i]['id']==b) for i in ix])
  for s,kinds in sets.items():
   for kind,z in kinds.items():
    p=np.array(z['predictions']);r=rankdata(p);n1=sum(y);n0=len(y)-n1;auc=float((sum(r[y==1])-n1*(n1+1)/2)/(n1*n0));assert auc==z['AUC'];checks.append(dict(pair=pair,features=s,classifier=kind,independent_rank_AUC=auc))
 # Record closure incompleteness exactly; do not replace the original seal.
 initial=load('INPUTS.json')['files'];runtime=load('generated/pilot_packets.jsonl.IO.json')['files'];known={q['path'] for q in initial}
 supplemental=[q for q in runtime if q['path'] not in known and not q['path'].startswith(str(O)+'/')]
 for q in supplemental:assert pin(q['path'])==q
 assert not (O/'EYE_ACCESS_LOCK.json').exists() and not (O/'FINAL_SEAL.json').exists()
 assert not any((G/(s+'_packets.jsonl')).exists() for s in ['train','test'])
 save('AUDIT.json',dict(code_pins_unchanged=True,feature_count=len(NAMES_FEATURES),blocks={k:len(v) for k,v in BLOCKS.items()},groups=len(groups),arm_counts=arm_counts,outer_fold_EN_FI=balance,group_leakage=0,matched_K0_LF_core_checks=match,independent_K0_seed_checks=independent,rank_AUC_checks=checks,runtime_closure_supplement=supplemental,closure_note='One declared lazy factory dependency, marathon7_encoders, was not hashed in INPUTS before draw. Its runtime hash was closed with packets before analysis. Retained as a freeze-closure limitation; no posthoc substitution/regrading. Pilot already fails.',eye_reads=0,main_draws=0,stop='instrument invalid: negative-control primary all-block AUC .6357421875 > .60'))
 save('STOP.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),verdict='instrument invalid',positive_AUC=pilot['positive_AUC'],negative_AUC=pilot['negative_AUC'],primary='all-block nested grouped-CV logistic',rule='User Stage2: If either control fails, STOP',stages={'1':'complete','2':'complete; negative control failed','3':'not run: explicit Stage2 STOP rule','4':'not run: explicit Stage2 STOP rule'},main_sealed_test_generated=False,eye_reads=0,readable_eye_text=False,no_model_selection_or_seed_replacement_after_failure=True))
 clock('Closeout closed-pilot audit checkpoint')
if __name__=='__main__':main()
