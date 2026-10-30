"""Prepilot instrument and end-to-end export/reconstruction controls."""
from common import *
import os
try: os.nice(10)
except PermissionError: save('PRIORITY_LIMITATION.json',dict(action='os.nice(10)',status='sandbox denied own-process lower priority; continuing one worker/pool',system_settings_changed=False))
import numpy as np,pickle,copy
import solver_v3 as S
S.install()
from learn import *
from features import NAMES_FEATURES,BLOCKS
from saved_vector import *

def fixture(probs,typical,separable=True,pooled=False):
 sets={'out':list(range(162)),'all':list(range(189)),**BLOCKS};b=dict(soft={},typical={'-1':{}},feature_sets=sets,heldout={})
 for a in PERSISTENT:
  for c in PERSISTENT:
   if PERSISTENT.index(a)<PERSISTENT.index(c):b['heldout'][a+'/'+c]={'out':{'logistic':{'SEPARABLE':separable and not (pooled and a=='LF4' and c=='LF3')}}}
 for s in ['out','all']:
  W=np.zeros((len(sets[s])+1,7));W[0]=np.log(probs);b['soft'][s]=dict(model=dict(W=W,mean=np.zeros(len(sets[s])),scale=np.ones(len(sets[s]))),T=1.)
 for s in ['out','all',*'PTSC']:
  b['typical']['-1'][s]={a:dict(mean=np.zeros(len(sets[s])),scale=np.ones(len(sets[s])),inv=np.eye(len(sets[s])),reference=np.ones(64)*(-1 if typical<.01 else 1)) for a in ARMS}
 return b

def run():
 G.mkdir(parents=True,exist_ok=True);clock('Stage1 before evaluator controls')
 P=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029')
 old=read_json(P/'EYE_READ.json');mapping=old['full']['features']
 with (P/'generated/final_models.pkl').open('rb') as f:b=pickle.load(f)
 z=evaluate(mapping,b);audit=compare(z,old['full'],1e-9);audit['independent']=compare(z,evaluate(mapping,b,independent=True),1e-9)
 save('OLD_SAVED_VECTOR_REPLAY.json',dict(status='PASS',**audit,verdict=z['verdict'],old_model_not_used_for_training=True))
 v=dict(zip(NAMES_FEATURES,[0.]*189));checks=[]
 specs=[('ALL MISFIT',[.94]+[.01]*6,0,True,False),('INDISTINGUISHABLE',[.94]+[.01]*6,.5,False,False),('SEPARABLE-FAVOURS K0',[.94]+[.01]*6,.5,True,False),('SEPARABLE-UNDECIDED',[1/7]*7,.5,True,False),('SEPARABLE-FAVOURS LF',[.02,.47,.47,.01,.01,.01,.01],.5,True,True),('SEPARABLE-UNDECIDED',[.02,.47,.47,.01,.01,.01,.01],.5,True,False)]
 for i,(expected,p,t,sep,pool) in enumerate(specs):
  b=fixture(p,t,sep,pool);p1=G/f'branch{i}.pkl';export(b,p1);z=evaluate(v,reload(p1));assert z['verdict']==expected
  product=dict(cohort='fixture'+str(i),eye=z,controls={'pass':True},eye_LOMO_availability=lomo_table('fixture'+str(i)))
  write_products(G/f'first{i}',product)
  # Rebuild model and deterministic final table/prose into an empty directory.
  dest=G/f'empty_reconstruction{i}';dest.mkdir();export(fixture(p,t,sep,pool),dest/'model.pkl');r=evaluate(v,reload(dest/'model.pkl'));product2=dict(product,eye=r);write_products(dest/'products',product2)
  assert (G/f'first{i}/RESULT.json').read_bytes()==(dest/'products/RESULT.json').read_bytes()
  assert (G/f'first{i}/REPORT.md').read_bytes()==(dest/'products/REPORT.md').read_bytes();checks.append(expected)
 b=fixture([.94]+[.01]*6,.5)
 for s in b['typical']['-1'].values():
  for m in s.values():m['reference']=np.zeros(64)
 q=evaluate(v,b);assert all(x['equal']==64 and x['distance_rank']==.5 for s in q['typicality'].values() for x in s.values())
 assert evaluate(dict(reversed(list(v.items()))),b)==q
 rejected=[]
 for name,val in [('missing',{k:x for k,x in v.items() if k!=NAMES_FEATURES[0]}),('nonfinite',dict(v,**{NAMES_FEATURES[0]:float('inf')}))]:
  try:vector(val);raise AssertionError('accepted invalid features')
  except ValueError:rejected.append(name)
 try:unique_object([('x',1),('x',2)]);raise AssertionError('duplicate accepted')
 except ValueError:rejected.append('duplicate feature JSON key')
 meta=[dict(trial=t,id=a) for t in [1,3] for a in ARMS+['K0-independent']];validate_groups(meta,2)
 for name,m in [('missing group',[{k:v for k,v in meta[0].items() if k!='trial'},*meta[1:]]),('duplicate group',[*meta,meta[0]])]:
  try:validate_groups(m,2);raise AssertionError('invalid group accepted')
  except ValueError:rejected.append(name)
 # Deliberately large artificial feature shift, and identical features with both labels.
 # These demonstrate sensitivity, not power against a small physical difference.
 rng=np.random.default_rng(384000001);sens={}
 for mode in ['K0_FA16_shift','identical_law_labels']:
  X=rng.normal(size=(128,189));y=np.tile([0,1],64);groups=np.repeat(np.arange(64),2)
  if mode=='K0_FA16_shift':X+=10*(2*y[:,None]-1)
  else:X[1::2]=X[::2]
  tr=groups<32;out={}
  for s,cols in [('out',list(range(162))),('all',list(range(189)))]:
   p,cv=tune(X[tr][:,cols],y[tr],groups[tr],'logistic');m=fit_log(X[tr][:,cols],y[tr],p);pred=predict(m,X[~tr][:,cols]);a=auc(y[~tr],pred)
   assert (a>=.90 if mode=='K0_FA16_shift' else a==.5),(mode,s,a)
   out[s]=dict(AUC=a,selected_penalty=p,cv_losses=cv)
  sens[mode]=out
 save('EVALUATOR_CONTROLS.json',dict(status='PASS',branches=checks,equal_distance_ties=True,reordered_mapping_canonicalized=True,rejections=rejected,serialized_export_reload_tables_final_prose_empty_reconstruction=True,instrument_sensitivity=sens,interpretation='Artificial instrument sensitivity only; no small physical-difference power claim'))
 clock('Stage1 controls complete checkpoint')
if __name__=='__main__':run()
