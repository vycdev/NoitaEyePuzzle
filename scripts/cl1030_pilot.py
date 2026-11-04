import sys;sys.dont_write_bytecode=True
"""Exposed development power pilot; never owner-gate credit."""
from cl1030_naming import *
from concurrent.futures import ThreadPoolExecutor

def prepare():
 clock('stage4_prepare')
 assert read(R/'ANNEAL_CONTROLS1030.json')['status']=='PASS'
 calls=[]
 for i in range(4):
  p=read(OG/f'dev{i}_packet.json');p.update(cap=300,limit=1,fault=0)
  assert list(map(len,p['cr']))==SHAPE and math.prod(map(len,p['dom']))==1
  write(G/f'pilot{i}_packet.json',p)
  for arm in [2,3]:calls.append(dict(plant=i,arm=arm,name=f'pilot{i}_arm{arm}',seed=1030400000+10*i+arm,packet=pin(G/f'pilot{i}_packet.json')))
 write(R/'POWER_PROTOCOL1030.json',dict(status='FROZEN_BEFORE_SOLVING',binary=pin(G/'anneal_engine'),source=pin(ROOT/'scripts/cl1030_anneal.cpp'),model=pin(H13/'generated/models/A27_order5.bin'),calls=calls,cap_native_seconds=300,arms={'2':'ANNEAL','3':'P1'},information='true keyword supplied;151 known letters;free card naming; four exposed992 plants',rule='one arm >=3/4; each >=98% correct, legal key and exact full physical re-encryption certifying all residuals as ciphertext-equivalent; all8 outputs sealed before grading; exposed development earns no owner-gate credit',no_language_threshold=True,first_witness_stop=True,baseline992='1/4 uniform at300seconds'))
 clock('stage4_inputs_frozen',calls=8)

def run():
 clock('stage4_power_start');f=read(R/'POWER_PROTOCOL1030.json');assert sha(G/'anneal_engine')==f['binary']['sha256']
 def work(c):
  p=read(c['packet']['path']);hs,s=naming(c['name'],p,c['arm'],True,c['seed']);print(c['name'],s['status'],s['anneal_evaluations'],flush=True);return dict(**c,summary=s)
 with ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(work,f['calls']))
 write(R/'POWER_OUTPUT_SEAL1030.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_grading=True,outputs=[dict(name=r['name'],output=r['summary']['output'])for r in rows]))
 # Evaluator starts only after all8 streams are sealed.
 import numpy as np
 model=np.fromfile(H13/'generated/models/A27_order5.bin',dtype='<f4');powers=[27**i for i in range(6)];offsets=[0]*6
 for n in range(2,6):offsets[n]=offsets[n-1]+powers[n-1]
 def score(ct,w,q,cr):
  moves=physical_actions(83,27,w);depth=0;lp=0.;full=True
  for b,body in enumerate(ct):
   pos=list(q);ctx=0;h=0
   for t,label in enumerate(body):
    site=pos[label]
    if site%3 or site>=81:full=False;break
    a=site//3
    if t<len(cr[b])and a!=cr[b][t]:full=False;break
    n=min(h+1,5);lp+=float(model[offsets[n]+ctx*27+a]);ctx=(ctx*27+a)%powers[4];h=min(4,h+1);depth+=1;pos=[moves[a][p]for p in pos]
  return dict(depth=depth,logp=lp,fitness=6*depth+lp,full=full)
 grades=[];certs=[]
 for r in rows:
  p=read(r['packet']['path']);ans=read(H981/f'answers/ladder2_{r["plant"]}.json');truth=ans['source']['plaintext'];out=[json.loads(v)for v in Path(r['summary']['output']['path']).read_text().splitlines()][:-1];correct=0;valid=False
  for h in out:
   text=decode(p['ct'],h['w'],h['q']);assert text==h['text'] and encrypt(text,h['w'],h['q'])==p['ct'];assert sorted(h['q'])==list(range(83))and all(0<=a<27 for a in h['w']);assert all(t[:len(c)]==c for t,c in zip(text,p['cr']))
   correct=max(correct,sum(x==y for a,b in zip(text,truth)for x,y in zip(a,b)));valid=True
   certs.append(dict(name=r['name'],legal_key=True,exact_ciphertext_reencryption=True,characters=1027,residual_equivalence='Constructive certificate: this complete legal CL key re-encrypts the emitted text to the identical full nine-body ciphertext. No partial projection is certified.',output=r['summary']['output']))
  bestq=r['summary']['best_q'];bestscore=score(p['ct'],ans['w'],bestq,p['cr'])if sorted(bestq)==list(range(83))else None
  grades.append(dict(name=r['name'],plant=r['plant'],arm=r['arm'],correct=correct,accuracy=correct/1027,passed=correct>=math.ceil(.98*1027)and valid,emissions=len(out),truth_score=score(p['ct'],ans['w'],ans['q'],p['cr']),best_anneal_score=bestscore,summary=r['summary']))
 totals={str(a):sum(r['passed']for r in grades if r['arm']==a)for a in [2,3]};passed=any(v>=3 for v in totals.values())
 write(R/'POWER1030.json',dict(status='PASS'if passed else'FAIL_POWER',per_arm=totals,grades=grades,certificates=certs,gate_credit=False,gate_calls=0,eye_fitted_calls=0,reason='Development power prerequisite; fresh full-domain pilot and owner gate are conditional on>=3/4'))
 clock('stage4_complete',per_arm=totals,passed=passed)
if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
