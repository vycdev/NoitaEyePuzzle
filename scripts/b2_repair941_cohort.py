"""Preparation and post-output-seal grading; never imported by numerical workers."""
from b2_repair941_jobcommon import *

from source917 import gibbs
from salad917 import salad
from adversaries917 import validate_plan
from filler917 import BOOKCACHE,Book
import iarc918
ORDER=['PLANT','NONE','PLANT','WORD_SALAD','PLANT','NONE','PLANT','WORD_SALAD','I_ARC']
BOOKS=[580,968,967,700]

def prepare(base,mode):
 base=Path(base);mp=base/'MANIFEST.json'
 if mp.exists():
  manifest=read(mp)
  assert manifest['gate_sha256']==sha(R/GATE_NAME)
  for r in manifest['rows']:
   assert sha(base/r['input'])==r['input_sha256'] and (base/r['truth']).exists()  # Truth authenticated only after output seal in grade().
  return manifest
 # New book objects use task-owned generated texts; historical books stay untouched.
 for bid in BOOKS:
  bk=Book.__new__(Book);bk.bid=bid;bk.A=27;bk.text=(G/f'text{bid}.txt').read_text();bk.seq=np.load(G/f'seq{bid}.npy');bk.starts=np.asarray([m.start() for m in re.finditer(r'(?<!\S)\S',bk.text)],np.int64);bk.cache={};BOOKCACHE[bid]=bk
 native=Native();rows=[];plant=0
 kinds=ORDER if mode=='gate' else ['PLANT','NONE','PLANT','WORD_SALAD']
 seedbase=941200000 if mode=='gate' else 941300000
 for i,kind in enumerate(kinds):
  seed=seedbase+10000*i;A=27;key=ENC.key(random.Random(seed+1),A)
  if kind in ['PLANT','I_ARC']:
   bid=BOOKS[plant] if kind=='PLANT' else BOOKS[0];p=natural(A,bid,seed);pt=p['plaintext'];provenance={k:v for k,v in p.items() if k!='plaintext'}
   if kind=='PLANT':plant+=1
  elif kind=='NONE':pt,attempts=gibbs(A,seed);provenance=dict(seed=seed,attempts=attempts)
  else:pt=salad(A,seed);provenance=dict(seed=seed)
  validate_plan(pt,A)
  if kind=='I_ARC':
   key=iarc918.make_key(seed+1,A);cipher=[iarc918.encode(body,key,False)[0] for body in pt]
  else:cipher=ENC.encode(pt,**key)
  case=f'{i:02d}_{kind}';supplied=key['w'][:2] if mode=='pilot' else None
  labels,stats=native.labels(cipher,A);inp=dict(case=case,A=A,ciphertext=cipher,labels=labels.tolist(),supplied=supplied)
  ip=f'inputs/{case}.json';ap=f'sealed_truth/{case}.json';write(base/ip,inp);write(base/ap,dict(case=case,kind=kind,plaintext=pt,key=key,provenance=provenance))
  fixed=supplied+[-1]*4 if supplied is not None else [-1]*6
  rows.append(dict(case=case,kind=kind,input=ip,truth=ap,input_sha256=sha(base/ip),truth_sha256=sha(base/ap),total_words=countwords(A,labels,fixed),label_filter=stats))
 rate=read(R/'FORECAST.json')['conservative_rates'][selected()]
 manifest=dict(mode=mode,rows=rows,gate_sha256=sha(R/GATE_NAME),rule_sha256=sha(D917/'READABILITY_V3.md'),forecast_two_worker_hours=sum(r['total_words'] for r in rows)/rate/7200,rate_904=rate,generated_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),blinding='Procedural file separation; workers read only serialized ciphertext inputs, chunk fixes and frozen T models. No OS-enforced blindness.')
 write(mp,manifest);return manifest

def grade(base,row,output):
 base=Path(base);op=base/'outputs'/f"{row['case']}.json";sp=op.with_suffix('.seal.json')
 # Output is durable and hash-sealed before the first truth read for this case.
 write(op,output);write(sp,dict(output_sha256=sha(op),input_sha256=row['input_sha256'],sealed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 assert sha(base/row['truth'])==row['truth_sha256'];truth=read(base/row['truth']);inp=read(base/row['input']);best=output['best']
 check=load('physical918_grade',S/'checker898.py');reencrypt=False;correct=0;diff=[]
 if best:
  k=best['key'];assert k['A']==27 and len(k['w'])==6 and all(0<=x<27 for x in k['w']) and 1<=k['mul']<83 and 0<=k['off']<83
  pt=best['plaintext'];assert check.physical(pt,k)==inp['ciphertext'] and check.physical(inp['ciphertext'],k,True)==pt
  assert accepts_v3(features_v3(pt,27),RULE,27);reencrypt=True
  correct=sum(a==b for a,b in zip(sum(pt,[]),sum(truth['plaintext'],[])))
  diff=[dict(body=b,position=t,planted=a,recovered=z) for b,(xs,ys) in enumerate(zip(truth['plaintext'],pt)) for t,(a,z) in enumerate(zip(xs,ys)) if a!=z]
 # Both the planted and alternative witnesses under legal B2 keys certify each difference.
 if truth['kind']!='I_ARC':assert check.physical(truth['plaintext'],truth['key'])==inp['ciphertext']
 passed=(reencrypt and correct>=1007) if truth['kind']=='PLANT' else not bool(output['accepted_count'])
 result=dict(case=row['case'],kind=truth['kind'],complete=True,pass_record=passed,correct=correct,characters=1027,exact_plaintext=correct==1027,accepted_count=output['accepted_count'],reencrypt=reencrypt,equivalence_certified=reencrypt and truth['kind']=='PLANT',differences=diff,output_sha256=sha(op),seal_sha256=sha(sp),tested_words=output['tested_words'],seconds=output['seconds'])
 write(base/'grades'/f"{row['case']}.json",result);return result
