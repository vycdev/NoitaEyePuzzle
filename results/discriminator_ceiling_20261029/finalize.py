"""One locked input read; no training, selection or parameter fitting."""
from common import *
from features import features,detect,NAMES_FEATURES,BLOCKS,NAMES
from learn import logits,probability,typical_distance
import numpy as np,pickle,fcntl

def verdict(heldout,probs,typical):
 pairs=[k for k in heldout if all(a in PERSISTENT for a in k.split('/'))]
 misfit=[s for s in ['out','all'] if all(typical[s][a]['rank']>.99 for a in ARMS)]
 if misfit:return dict(verdict='ALL MISFIT',feature_sets=misfit)
 if all(heldout[k]['out']['logistic']['CI95'][1]<.70 for k in pairs):return dict(verdict='INDISTINGUISHABLE',scope='Frozen primary classifier and synthetic prior only; not an information-theoretic ceiling.')
 order=sorted(ARMS,key=lambda a:-probs['all'][a]);a,b=order[:2]
 if any(heldout[k]['out']['logistic']['AUC']>=.80 for k in pairs) and typical['all'][a]['rank']<=.95 and probs['all'][a]>=3*probs['all'][b]:return dict(verdict='SEPARABLE-FAVOURS '+a,probability_ratio=probs['all'][a]/probs['all'][b])
 return dict(verdict='SEPARABLE-UNDECIDED')

def evaluate(S,bundle,drop=-1,H=None):
 vals,context=features(S,drop=drop,H=H);v=np.array([list(vals.values())]);probs={};typ={}
 for s,model in bundle['soft'].items():
  p=probability(logits(model['model'],v[:,bundle['feature_sets'][s]]),model['T'])[0];probs[s]=dict(zip(ARMS,map(float,p)))
 for s,models in bundle['typical'][str(drop)].items():
  cols=bundle['feature_sets'][s] if s in bundle['feature_sets'] else BLOCKS[s];typ[s]={}
  for a,m in models.items():
   d=float(typical_distance(m,v[:,cols])[0]);ref=m['reference'];less=int(sum(ref<d));equal=int(sum(ref==d));rank=(less+.5*equal+.5)/(len(ref)+1)
   typ[s][a]=dict(distance=d,rank=rank,less=less,equal=equal,n=len(ref))
 result=dict(probabilities=probs,typicality=typ,context=context,**verdict(bundle['heldout'],probs,typ))
 if result['verdict']=='ALL MISFIT':result['driving_block']=max('PTSC',key=lambda b:min(typ[b][a]['rank'] for a in ARMS))
 if drop<0:result['features']=vals
 return result

def consume_once(input_path,model_path,lock_path,seal):
 # Both rehearsal and actual Eye use THIS branch, including exclusive creation/flock.
 for q in seal['files']:assert pin(q['path'])==q,q['path']
 fd=os.open(lock_path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 with os.fdopen(fd,'w') as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
  json.dump(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),input_path=str(input_path),status='exclusive access reserved; no retry',seal_files=seal['files']),lock);lock.flush()
  raw=Path(input_path).read_bytes()  # The sole input open/read. Never pin the input separately.
  record=json.loads(raw);S=[record['messages'][n]['values'][1:] for n in NAMES]
  assert list(map(len,S))==[98,102,117,101,136,123,118,119,113]
  assert all(type(v) is int and 0<=v<83 for s in S for v in s)
  with Path(model_path).open('rb') as f:bundle=pickle.load(f)
  H=detect(S);full=evaluate(S,bundle,H=H);drops={n:evaluate(S,bundle,drop=i,H=H) for i,n in enumerate(NAMES)}
  return dict(full=full,leave_one_message_out=drops,input_reads=1,input_sha256=hashlib.sha256(raw).hexdigest(),framing='Remove c0 only; immutable c1 lengths/openings; no key/source fitting',characters=1027)

def eye():
 clock('Stage4 before sole Eye read');seal=load('FINAL_SEAL.json');assert load('REHEARSAL.json')['pass']
 z=consume_once(ROOT/'data/derived/messages.json',G/'final_models.pkl',O/'EYE_ACCESS_LOCK.json',seal)
 save('EYE_RESULT.json',z);assert load('EYE_RESULT.json')==z
 clock('Stage4 sole Eye read complete checkpoint')
 print(json.dumps(dict(verdict=z['full']['verdict'],probabilities=z['full']['probabilities'],ranks={s:{a:q['rank'] for a,q in d.items()} for s,d in z['full']['typicality'].items()},context=z['full']['context'],omission_verdicts={k:d['verdict'] for k,d in z['leave_one_message_out'].items()})),flush=True)
if __name__=='__main__':eye()
