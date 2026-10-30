from common import *
import numpy as np,pickle
from saved_vector import read_json,reload,compare
from learn import predict,logits,probability
from study import pair

def compare_runs(a,b):
 a=Path(a);b=Path(b);maxp=0.;maxcoef=0.;byte_differences=[]
 for name in ['train','test']:
  for suffix in ['_packets.jsonl','_jobs.json']:
   p=a/'generated'/(name+suffix);q=b/'generated'/(name+suffix);assert p.read_bytes()==q.read_bytes()
  with (a/'generated'/(name+'_features.pkl')).open('rb') as f:x=pickle.load(f)
  with (b/'generated'/(name+'_features.pkl')).open('rb') as f:y=pickle.load(f)
  assert x['meta']==y['meta'] and x['contexts']==y['contexts']
  for key in ['X','drops']:assert np.array_equal(x[key],y[key])
 with (a/'generated/test_features.pkl').open('rb') as f:test=pickle.load(f)
 x=reload(a/'generated/final_models.pkl');y=reload(b/'generated/final_models.pkl')
 for key,ss in x['pair_models'].items():
  for s,mm in ss.items():
   X,_,_=pair(test,*key.split('/'),x['feature_sets'][s])
   for kind,m in mm.items():
    n=y['pair_models'][key][s][kind];maxp=max(maxp,float(max(abs(predict(m,X)-predict(n,X)))))
    if kind=='logistic':maxcoef=max(maxcoef,float(max(abs(m['w']-n['w']))))
 for s,m in x['soft'].items():
  X=test['X'][:,x['feature_sets'][s]];n=y['soft'][s]
  maxp=max(maxp,float(np.max(abs(probability(logits(m['model'],X),m['T'])-probability(logits(n['model'],X),n['T'])))))
  maxcoef=max(maxcoef,float(np.max(abs(m['model']['W']-n['model']['W']))))
 assert maxp<=1e-8
 for key in x['typical']:
  for s in x['typical'][key]:
   for arm in ARMS:
    for q in ['mean','scale','inv','reference']:assert np.array_equal(x['typical'][key][s][arm][q],y['typical'][key][s][arm][q])
 for f in ['models_frozen.pkl','final_models.pkl']:
  if (a/'generated'/f).read_bytes()!=(b/'generated'/f).read_bytes():byte_differences.append('generated/'+f)
 ra=read_json(a/'RESULT.json');rb=read_json(b/'RESULT.json');assert ra==rb
 assert (a/'REPORT.md').read_bytes()==(b/'REPORT.md').read_bytes()
 return dict(status='PASS',source_key_witnesses_byte_identical=True,full_and_omission_arrays_exact=True,all_typicality_parameters_exact=True,max_prediction_difference=maxp,max_coefficient_difference=maxcoef,prediction_tolerance=1e-8,models_with_byte_differences=byte_differences,deterministic_tables_report_exact=True,model_byte_note='Clock-bearing per-fit certificates differ; numerical arrays/predictions separately checked')
if __name__=='__main__':
 r=compare_runs(*sys.argv[1:]);save(Path(sys.argv[1]).name.upper()+'_RECONSTRUCTION.json',r);print(json.dumps(r))
