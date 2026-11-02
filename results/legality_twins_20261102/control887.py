from common887 import *
from stats887 import *
from battery887 import *
from final887 import finalize

def load(stage):return [r for t in ['SB3L','FSL']for r in lines(G/stage/(t+'.jsonl'))]
def evaluate(stage,setting=None):
 rows=load(stage);rows=[r for r in rows if setting is None or r['setting']==setting];tr=[r for r in rows if r['index']<256];te=[r for r in rows if r['index']>=256];X=matrix(tr,NAMES);names=[n for j,n in enumerate(NAMES)if max(X[:,j])>min(X[:,j])];m=fit(tr,names);z=scores(m,te);out={}
 for text in ['pooled','SB3L','FSL']:
  ix=[i for i,r in enumerate(te)if text=='pooled'or r['text']==text];out[text]=auc_ci([te[i]['y']for i in ix],z[ix],(stage,setting,text))
 tables={text:comparison([r for r in te if text=='pooled' or r['text']==text],NAMES)for text in ['pooled','SB3L','FSL']}
 return dict(AUC=out,features=tables['pooled'],feature_splits=tables,model=m,n_train=len(tr),n_test=len(te)),tr,te

def run():
 checkpoint('stage2_analysis_before');out={};v,tr,te=evaluate('positive');out['positive']=v
 positive=all(q['auc']>=.8 for q in v['AUC'].values())
 ps=[];locations=[]
 for stage in ['null_W','null_K']:
  out[stage]={}
  for setting in ['NAT','DOOR']:
   v,_,_=evaluate(stage,setting);out[stage][setting]=v
   for qs in v['feature_splits'].values():
    for q in qs:ps.append(q['p']);locations.append(q)
 for q,p in zip(locations,holm(ps)):q['Holm_p']=p
 null_pass=all(.44<=q['auc']<=.56 for stage in ['null_W','null_K']for v in out[stage].values()for q in v['AUC'].values())and not any(q['Holm_p']<.01 for q in locations)
 packets=list(lines(G/'invariance_packets.jsonl'));kw=next(q for q in packets if q['packet']['route']=='K');ww=next(q for q in packets if q['packet']['route']=='W')
 ctx=dict(invariance=read(D/'INVARIANCE.json'),train=tr,test=te,witnesses=[(kw['packet'],kw['key']),(ww['packet'],ww['key'])],reference_method='disjoint_calibration_shared_reference_empirical',placement_features={},extractor=measure)
 assert finalize(ctx,{},False)['label']=='NOT_POWERED'
 faults={}
 for fault in ['non_invariant','noncommitted_eye','train_test_leak','iid_shared_reference','K_as_W']:
  c=copy.deepcopy({k:v for k,v in ctx.items()if k!='extractor'});c['extractor']=measure
  if fault=='non_invariant':
   def bad(S):return dict(measure(S),numeric_face_sum=sum(sum(s)for s in S))
   c['extractor']=bad
  elif fault=='noncommitted_eye':c['placement_features']={'S2':dict(receipt='results/legality_twins_20261102/generated/fake_eye.json')}
  elif fault=='train_test_leak':c['test']=c['test']+[c['train'][0]]
  elif fault=='iid_shared_reference':c['reference_method']='iid_uniform_one_sample'
  else:
   wrong=copy.deepcopy(ww['key']);wrong['route']='K';c['witnesses'][0]=(kw['packet'],wrong)
  z=finalize(c,{},False);assert z['label']=='FAILED_CONTROL',(fault,z);faults[fault]=z
 out.update(passed=positive and null_pass,positive_pass=positive,null_pass=null_pass,final_path_faults=faults,invariance=read(D/'INVARIANCE.json'),classifier='fixed train-standardized logistic penalty10; positive n512 split256/256; null n768 split256/512, per arm setting text',null_Holm_family=len(ps),label='POWERED'if positive else'NOT_POWERED')
 write(D/'CONTROLS.json',out);checkpoint('stage2_complete',positive=positive,null_pass=null_pass)
if __name__=='__main__':run()
