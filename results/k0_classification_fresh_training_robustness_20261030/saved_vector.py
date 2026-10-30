"""Named-vector-only classification. No cipher packets or feature extraction API."""
from common import *
from features import NAMES_FEATURES,BLOCKS
from learn import logits,probability,typical_distance
import numpy as np,pickle,math

def unique_object(pairs):
 z={}
 for k,v in pairs:
  if k in z:raise ValueError('duplicate JSON key '+k)
  z[k]=v
 return z

def read_json(path):return json.loads(Path(path).read_text(),object_pairs_hook=unique_object)
def vector(mapping):
 if set(mapping)!=set(NAMES_FEATURES) or len(mapping)!=189:raise ValueError('Missing/extra feature names')
 v=np.array([[mapping[n] for n in NAMES_FEATURES]],dtype=float)
 if not np.all(np.isfinite(v)):raise ValueError('nonfinite features')
 return v

def validate_groups(meta,n):
 seen=set();groups={}
 for m in meta:
  if not isinstance(m.get('trial'),int) or m.get('id') not in ARMS+['K0-independent']:raise ValueError('missing/invalid group ID or arm')
  k=(m['trial'],m['id'])
  if k in seen:raise ValueError('duplicate group/arm ID')
  seen.add(k);groups.setdefault(m['trial'],set()).add(m['id'])
 if len(groups)!=n or any(v!=set(ARMS+['K0-independent']) for v in groups.values()):raise ValueError('incomplete group')
 return sorted(groups)

def decision(heldout,probs,typical):
 pairs=[k for k in heldout if all(a in PERSISTENT for a in k.split('/'))]
 if all(typical['out'][a]['typicality']<.01 for a in ARMS):return dict(verdict='ALL MISFIT',feature_set='out')
 if not any(heldout[k]['out']['logistic']['SEPARABLE'] for k in pairs):return dict(verdict='INDISTINGUISHABLE',scope='Frozen primary learner, source/key mixture and empirical null only.')
 p=dict(probs['all']);t={a:typical['out'][a]['typicality'] for a in ARMS}
 pooled=not heldout['LF4/LF3']['out']['logistic']['SEPARABLE']
 if pooled:p['LF']=p.pop('LF4')+p.pop('LF3');t['LF']=max(t.pop('LF4'),t.pop('LF3'))
 order=sorted(p,key=lambda a:-p[a]);a,b=order[:2]
 if t[a]>=.05 and p[a]>=3*p[b]:return dict(verdict='SEPARABLE-FAVOURS '+a,probability_ratio=p[a]/p[b],LF_pooled=pooled,ratio_probabilities=p)
 return dict(verdict='SEPARABLE-UNDECIDED')

def evaluate(mapping,bundle,drop=-1,independent=False):
 v=vector(mapping);probs={};typ={}
 for s,model in bundle['soft'].items():
  cols=bundle['feature_sets'][s];m=model['model'];x=v[0,cols]
  if independent:
   z=[sum([float(m['W'][0,k])]+[float((x[j]-m['mean'][j])/m['scale'][j]*m['W'][j+1,k]) for j in range(len(x))])/model['T'] for k in range(7)]
   e=[math.exp(q-max(z)) for q in z];p=[q/sum(e) for q in e]
  else:p=probability(logits(m,v[:,cols]),model['T'])[0]
  probs[s]=dict(zip(ARMS,map(float,p)))
 for s,models in bundle['typical'][str(drop)].items():
  cols=bundle['feature_sets'].get(s,BLOCKS.get(s));typ[s]={}
  for a,m in models.items():
   if independent:
    z=(v[0,cols]-m['mean'])/m['scale'];d=sum(float(z[i])*sum(float(m['inv'][i,j])*float(z[j]) for j in range(len(z))) for i in range(len(z)))
   else:d=float(typical_distance(m,v[:,cols])[0])
   ref=np.asarray(m['reference']);less=int(sum(ref<d));equal=int(sum(ref==d));rank=(less+.5*equal+.5)/(len(ref)+1);q99=float(np.quantile(ref,.99))
   typ[s][a]=dict(distance=d,distance_rank=rank,typicality=1-rank,less=less,equal=equal,n=len(ref),distance_over_ref_q99=d/q99 if q99>0 else 0.)
 result=dict(probabilities=probs,typicality=typ,**decision(bundle['heldout'],probs,typ))
 if result['verdict']=='ALL MISFIT':
  score={b:min(typ[b][a]['distance_over_ref_q99'] for a in ARMS) for b in 'PTSC'}
  result.update(driving_block=max(score,key=score.get),driving_block_min_distance_over_ref_q99=score)
 p=dict(probs['all']);pooled=not bundle['heldout']['LF4/LF3']['out']['logistic']['SEPARABLE']
 if pooled:p['LF']=p.pop('LF4')+p.pop('LF3')
 others={a:q for a,q in p.items() if a!='K0'};result['K0_top_runner_ratio']=p['K0']/max(others.values());result['ratio_LF_pooled']=pooled
 return result

def compare(a,b,tol):
 pd=max(abs(a['probabilities'][s][k]-b['probabilities'][s][k]) for s in a['probabilities'] for k in ARMS)
 dd=max(abs(a['typicality'][s][k]['distance']-b['typicality'][s][k]['distance']) for s in a['typicality'] for k in ARMS)
 ranks=all(a['typicality'][s][k]['distance_rank']==b['typicality'][s][k]['distance_rank'] for s in a['typicality'] for k in ARMS)
 assert pd<=tol and dd<=tol and ranks and a['verdict']==b['verdict'],(pd,dd,ranks)
 return dict(max_probability_difference=pd,max_distance_difference=dd,identical_ranks=ranks,identical_verdict=True)

def export(bundle,path):
 bundle['canonical_feature_names']=list(NAMES_FEATURES)
 with Path(path).open('xb') as f:pickle.dump(bundle,f)
def reload(path):
 with Path(path).open('rb') as f:b=pickle.load(f)
 assert b['canonical_feature_names']==list(NAMES_FEATURES);return b

def lomo_table(cohort):
 schema=read_json(CODE/'CACHE_SCHEMA.json')
 return [dict(cohort=cohort,message=r['message'],new_eye_LOMO='UNAVAILABLE',historical_346=r) for r in schema['historical']]

def prose(z):
 lines=[f"Cohort {z['cohort']}: {z['eye']['verdict']} (conditional on the frozen mixture and reused346 null).",'','Arm | Out probability | All probability | Out typicality | All typicality','--- | ---: | ---: | ---: | ---:']
 for a in ARMS:lines.append(f"{a} | {z['eye']['probabilities']['out'][a]:.12g} | {z['eye']['probabilities']['all'][a]:.12g} | {z['eye']['typicality']['out'][a]['typicality']:.12g} | {z['eye']['typicality']['all'][a]['typicality']:.12g}")
 lines+=['',f"K0 ratio: {z['eye']['K0_top_runner_ratio']:.12g}. Instrument: {z['controls']['pass']}. No readable Eye plaintext; no recovery credit.",'','Message | Fresh Eye LOMO | Historical346 verdict | Historical346 all K0 probability | Historical346 out K0 typicality','--- | --- | --- | ---: | ---:']
 for r in z['eye_LOMO_availability']:
  h=r['historical_346'];lines.append(f"{r['message']} | UNAVAILABLE | {h['historical_verdict']} | {h['historical_K0_all_probability']:.12g} | {h['historical_K0_out_typicality']:.12g}")
 return '\n'.join(lines)+'\n'
def write_products(out,z):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 with (out/'RESULT.json').open('x') as f:json.dump(z,f,indent=2,allow_nan=False);f.write('\n')
 (out/'REPORT.md').write_text(prose(z))
