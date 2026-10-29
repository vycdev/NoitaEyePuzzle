"""Single locked descriptive classification; no Eye-dependent fitting."""
from common import *
from features import features,detect,NAMES_FEATURES,BLOCKS,NAMES
from learn import logits,probability,typical_distance
import numpy as np,pickle,fcntl

def verdict(heldout,probs,typical):
 pairs=[k for k in heldout if all(a in PERSISTENT for a in k.split('/'))]
 if all(typical['out'][a]['typicality']<.01 for a in ARMS):return dict(verdict='ALL MISFIT',feature_set='out')
 if not any(heldout[k]['out']['logistic']['SEPARABLE'] for k in pairs):return dict(verdict='INDISTINGUISHABLE',scope='Frozen primary learner, source/key mixture and empirical null only.')
 p=dict(probs['all']);t={a:typical['out'][a]['typicality'] for a in ARMS}
 pooled=not heldout['LF4/LF3']['out']['logistic']['SEPARABLE']
 if pooled:
  p['LF']=p.pop('LF4')+p.pop('LF3');t['LF']=max(t.pop('LF4'),t.pop('LF3'))
 order=sorted(p,key=lambda a:-p[a]);a,b=order[:2]
 if t[a]>=.05 and p[a]>=3*p[b]:return dict(verdict='SEPARABLE-FAVOURS '+a,probability_ratio=p[a]/p[b],LF_pooled=pooled,ratio_probabilities=p)
 return dict(verdict='SEPARABLE-UNDECIDED')

def evaluate(S,bundle,drop=-1,H=None):
 vals,context=features(S,drop=drop,H=H);v=np.array([list(vals.values())]);probs={};typ={}
 for s,model in bundle['soft'].items():
  p=probability(logits(model['model'],v[:,bundle['feature_sets'][s]]),model['T'])[0];probs[s]=dict(zip(ARMS,map(float,p)))
 for s,models in bundle['typical'][str(drop)].items():
  cols=bundle['feature_sets'][s] if s in bundle['feature_sets'] else BLOCKS[s];typ[s]={}
  for a,m in models.items():
   d=float(typical_distance(m,v[:,cols])[0]);ref=m['reference'];less=int(sum(ref<d));equal=int(sum(ref==d));rank=(less+.5*equal+.5)/(len(ref)+1)
   typ[s][a]=dict(distance=d,distance_rank=rank,typicality=1-rank,less=less,equal=equal,n=len(ref),distance_over_ref_q99=d/float(np.quantile(ref,.99)) if np.quantile(ref,.99)>0 else 0.)
 result=dict(probabilities=probs,typicality=typ,context=context,**verdict(bundle['heldout'],probs,typ))
 if result['verdict']=='ALL MISFIT':
  score={b:min(typ[b][a]['distance_over_ref_q99'] for a in ARMS) for b in 'PTSC'}
  result.update(driving_block=max(score,key=score.get),driving_block_min_distance_over_ref_q99=score)
 if drop<0:result['features']=vals
 return result

def consume_once(input_path,model_path,lock_path,seal):
 for q in seal['files']:assert pin(q['path'])==q,q['path']
 fd=os.open(lock_path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'w') as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  json.dump(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),input_path=str(input_path),status='exclusive access reserved; no retry'),lock);lock.flush()
  raw=Path(input_path).read_bytes()
  record=json.loads(raw);S=[record['messages'][n]['values'][1:] for n in NAMES]
  assert list(map(len,S))==[98,102,117,101,136,123,118,119,113]
  assert all(type(v) is int and 0<=v<83 for s in S for v in s)
  with Path(model_path).open('rb') as f:bundle=pickle.load(f)
  H=detect(S);full=evaluate(S,bundle,H=H);drops={n:evaluate(S,bundle,drop=i,H=H) for i,n in enumerate(NAMES)}
  spreads={s:{a:dict(min=min(d['probabilities'][s][a] for d in drops.values()),max=max(d['probabilities'][s][a] for d in drops.values())) for a in ARMS} for s in ['out','all']}
  typ_spreads={a:dict(min=min(d['typicality']['out'][a]['typicality'] for d in drops.values()),max=max(d['typicality']['out'][a]['typicality'] for d in drops.values())) for a in ARMS}
  return dict(full=full,leave_one_message_out=drops,probability_spreads=spreads,out_typicality_spreads=typ_spreads,input_reads=1,input_sha256=hashlib.sha256(raw).hexdigest(),framing='Remove c0 only;1027 c1 characters; no key/source fitting',readable_plaintext=False)

def eye():
 clock('Stage4 before sole Eye read');seal=load('FINAL_SEAL.json');assert seal['status']=='SEALED' and load('REHEARSAL.json')['pass'] and load('CONTROLS.json')['pass']
 z=consume_once(ROOT/'data/derived/messages.json',G/'final_models.pkl',O/'EYE_ACCESS_LOCK.json',seal)
 save('EYE_READ.json',z);assert load('EYE_READ.json')==z
 clock('Stage4 sole Eye read complete checkpoint')
 print(json.dumps(dict(verdict=z['full']['verdict'],probabilities=z['full']['probabilities'],out_typicality={a:q['typicality'] for a,q in z['full']['typicality']['out'].items()})),flush=True)

if __name__=='__main__':eye()
