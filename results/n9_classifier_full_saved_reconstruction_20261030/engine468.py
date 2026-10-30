"""Independent exact catalogue pooling and whole-seed diagnostic calculations."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
import hashlib, itertools, math
from fractions import Fraction as F
import numpy as np
from rebuild468 import canonical, dist, dist2, pool, vectors, classify

def h(t):return hashlib.sha256(bytes(t)).hexdigest()
def bh(keys, centre):return hashlib.sha256(b''.join(bytes(t) for t in keys if dist(t,centre)<=9)).hexdigest()
def check_seed(s, expected_length=None):
 if not isinstance(s['id'],str) or not s['id']:raise ValueError('missing seed ID')
 if not isinstance(s['draws'],int) or s['draws']<0:raise ValueError('invalid draws')
 out={}
 for row in s['classes']:
  t=canonical(row['text']); src=F(row['source']); mass=F(row['conditional'])
  if expected_length is not None and len(t)!=expected_length:raise ValueError('incorrect length')
  if set(t)-{0,1,2} or src<0 or mass<0:raise ValueError('invalid class')
  if t in out:raise ValueError('duplicate class')
  out[t]=(src,mass)
 return s['draws'],out

def load_seeds(packet,expected_length=None):
 ids=[s['id'] for s in packet['seeds']]
 if len(ids)!=len(set(ids)):raise ValueError('duplicate seed')
 if packet.get('scheduled_count') is not None and len(ids)!=packet['scheduled_count']:raise ValueError('missing seed output')
 return [check_seed(s,expected_length) for s in packet['seeds']]

def weighted_quantile(pairs,q):
 if not pairs:return None
 pairs=sorted(pairs); total=sum(n for _,n in pairs)
 pos=q*(total-1); lo=math.floor(pos); hi=math.ceil(pos)
 def at(k):
  acc=0
  for x,n in pairs:
   acc+=n
   if k<acc:return x
  raise AssertionError('quantile overflow')
 return at(lo)+(at(hi)-at(lo))*(pos-lo)

def diagnostics(p, plant=None):
 n=len(p['seeds']);c=p['centre']; keys=p['keys']
 if c is None:return {'win_probability':None,'vectors':math.comb(2*n-1,n-1),'ordered':n**n,'gap_interval':None,'gap_mean':None,'seed_sd':None,'undefined_resamples':n**n}
 raw=[]
 for draws,d in p['seeds']:
  raw.append([F(d.get(t,(0,0))[0])*F(d.get(t,(0,0))[1])*draws for t in keys])
 scale=max(max(row) for row in raw)
 mat=np.array([[float(v/scale) for v in row] for row in raw]); ball=p['ball']; scores=mat @ ball.T
 win=0; valid=0; undefined=0; gaps=[]
 pi=keys.index(plant) if plant in keys else None
 seed_deltas=[]
 if pi is not None:
  for row in scores:
   denom=sum(mat[len(seed_deltas)])
   seed_deltas.append(float((row[c]-row[pi])/denom) if denom else None)
 for v,mult in vectors(n):
  counts=np.array(v); w=counts@mat; denom=float(sum(w))
  if denom<=0:undefined+=mult;continue
  row=counts@scores; maxscore=float(max(row)); winner=int(np.flatnonzero(row==maxscore)[0])
  if np.array_equal(ball[winner],ball[c]):win+=mult
  valid+=mult
  if pi is not None:gaps.append((float((row[c]-row[pi])/denom),mult))
 if gaps:
  total=sum(m for _,m in gaps);mean=sum(x*m for x,m in gaps)/total
  interval=[weighted_quantile(gaps,.025),weighted_quantile(gaps,.975)]
 else:mean=interval=None
 valid_seed=[x for x in seed_deltas if x is not None]
 return {'win_probability':win/valid if valid and not undefined else None,'vectors':math.comb(2*n-1,n-1),'ordered':n**n,'undefined_resamples':undefined,'gap_interval':interval,'gap_mean':mean,'seed_deltas':seed_deltas,'seed_sd':float(np.std(valid_seed,ddof=1)) if len(valid_seed)==n and n>1 else None}

def analyse(packet,expected_length=None,include_classes=True):
 seeds=load_seeds(packet,expected_length); p=pool(seeds); c=p['centre']; keys=p['keys']; allkeys=sorted(set().union(*(s[1] for s in seeds))) if seeds else []
 output={'num_seeds':len(seeds),'draws':[s[0] for s in seeds],'discovered_classes':len(allkeys),'positive_classes':len(keys),'normalization_defined':bool(p['total']),'selected':None,'per_seed':[],'prefixes':[],'candidate_scalars':[]}
 if c is not None:
  centre=keys[c];selected_ball=bh(keys,centre)
  output['selected']={'centre':h(centre),'ball':selected_ball,'ball_size':int(sum(p['ball'][c])),'mass':str(p['masses'][c]/p['total'])}
  output['bootstrap']=diagnostics(p)
 else:output['bootstrap']=None
 for n,d in seeds:
  q=pool([(n,d)]);qi=q['centre']
  if qi is None: output['per_seed'].append({'draws':n,'centre':None,'ball':None,'agreement':None})
  else:
   text=q['keys'][qi];ball=bh(keys,text)
   output['per_seed'].append({'draws':n,'centre':h(text),'ball':ball,'agreement':ball==selected_ball,'distance_to_pooled':dist(text,centre),'pooled_ball_mass':str(sum((w for t,w in zip(keys,p['weights']) if dist(t,text)<=9),F(0))/p['total'])})
 for upto in range(2,min(4,len(seeds))+1):
  q=pool(seeds[:upto]); d=diagnostics(q);prob=d['win_probability']; output['prefixes'].append({'n':upto,'win_probability':prob,'stable':prob is not None and prob>=.8,'centre':h(q['keys'][q['centre']]) if q['centre'] is not None else None,'ball':bh(q['keys'],q['keys'][q['centre']]) if q['centre'] is not None else None})
  if prob is not None and prob>=.8:break
 output['agreement']=sum(s['agreement'] is True for s in output['per_seed']) if c is not None else None
 if include_classes:
  totaldraw=sum(n for n,_ in seeds)
  for t in allkeys:
   s=next(d[t][0] for _,d in seeds if t in d)
   cond=sum((n*d.get(t,(0,F(0)))[1] for n,d in seeds),F(0))/totaldraw if totaldraw else None
   posterior=(s*cond/p['total']) if cond is not None and p['total'] else None
   output['candidate_scalars'].append({'hash':h(t),'conditional':str(cond) if cond is not None else None,'posterior':str(posterior) if posterior is not None else None})
 return output,p

def matching(p,meta):
 if not meta.get('discovered'):return []
 cond=meta.get('conditional'); post=meta.get('posterior');
 if cond is None or post is None or not p['total']:return None
 cond=F(str(cond)); post=float(F(str(post))); n=sum(d for d,_ in p['seeds']); matches=[]
 if not n:return None
 for t in sorted(set().union(*(s[1] for s in p['seeds']))):
  s=next(d[t][0] for _,d in p['seeds'] if t in d)
  x=sum((draw*d.get(t,(0,F(0)))[1] for draw,d in p['seeds']),F(0))/n
  if x==cond and abs(float(s*x/p['total'])-post)<=1e-12:matches.append(t)
 return matches

def grading(p,meta,summary):
 if meta.get('discovered') is False:return {'coarse':'DISCOVERY','labels':['DISCOVERY'],'compatible':0}
 if meta.get('discovered') is None:return {'coarse':'UNKNOWN','labels':[],'compatible':None}
 if meta.get('success') is True:return {'coarse':'SUCCESS','labels':['SUCCESS'],'compatible':None}
 if meta.get('success') is None:return {'coarse':'UNKNOWN','labels':[],'compatible':None,'reason':'success unavailable'}
 candidates=matching(p,meta)
 if candidates is None:return {'coarse':'POSTERIOR','labels':['UNRESOLVED'],'compatible':None,'reason':'missing scalar or denominator'}
 labels=[];ds=[]; n=len(p['seeds']); agreement=summary['agreement']; disagree=agreement is not None and agreement<n
 for t in candidates:
  d=diagnostics(p,t); interval=d['gap_interval']; lower=interval[0] if interval else None
  if p['centre'] is None or t not in p['keys']: delta=None
  else:delta=float((p['masses'][p['centre']]-p['masses'][p['keys'].index(t)])/p['total'])
  labels.append(classify(True,False,n,agreement or 0,lower,delta,d['seed_sd'],disagree,meta.get('reversal') is True));ds.append({'plant_hash':h(t),'delta':delta,**d})
 return {'coarse':'POSTERIOR','labels':sorted(set(labels)) if labels else ['UNKNOWN'],'compatible':len(candidates),'diagnostics':ds}
