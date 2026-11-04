import sys;sys.dont_write_bytecode=True
"""Synthetic-only CL naming call boundary and physical replay."""
from cl1030_common import *
def naming(name,p,arm,model=True,seed=1030300000):
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');ip.write_text(encode(p));start=time.monotonic()
 args=[str(G/'anneal_engine'),str(arm),str(H13/f'generated/models/A{p["a"]}_order5.bin')if model else'-',str(seed)]
 with ip.open()as fi,op.open('w')as fo:subprocess.run(args,stdin=fi,stdout=fo,check=True,timeout=p['cap']+30)
 rows=[json.loads(v)for v in op.read_text().splitlines()];s=rows[-1];s.update(name=name,arm=arm,seed=seed,input=pin(ip),output=pin(op),wall_seconds=time.monotonic()-start,cap=p['cap'])
 with(G/'NAMING_CALLS1030.jsonl').open('a')as f:f.write(json.dumps(s)+'\n')
 for h in rows[:-1]:
  text=decode(p['ct'],h['w'],h['q'],p['n'],p['a']);assert text==h['text'] and encrypt(text,h['w'],h['q'],p['n'],p['a'])==p['ct'];assert all(t[:len(c)]==c for t,c in zip(text,p['cr']))
 return rows[:-1],s

def brute_keys(ct,cr,n,a,dom):
 found=set()
 for w in itertools.product(*dom):
  moves=physical_actions(n,a,w)
  for q in itertools.permutations(range(n)):
   text=[];ok=True
   for body,known in zip(ct,cr):
    pos=list(q);out=[]
    for t,label in enumerate(body):
     site=pos[label]
     if site%3 or site//3>=a:ok=False;break
     letter=site//3
     if t<len(known)and known[t]!=letter:ok=False;break
     out.append(letter);pos=[moves[letter][p]for p in pos]
    if not ok:break
    text.append(out)
   if ok:found.add((tuple(w),q,tuple(map(tuple,text))))
 return found

def controls():
 clock('stage3_annealer_controls_start');rows=[];truths=[];faults=[]
 for i in range(12):
  # Reuse only exposed small controls, with their already published complete sets.
  p=historical(OG/'inputs'/f'tiny{i}.in');p.update(cap=.2,limit=500000,mode=1)
  expected=brute_keys(p['ct'],p['cr'],p['n'],p['a'],p['dom']);hs,s=naming(f'p1_tiny{i}',p,3,False,1030310000+i)
  assert s['exhaustive']and keyset(hs)==expected,('P1_COMPLETENESS',i,len(hs),len(expected),s)
  rows.append(dict(case=i,keys=len(expected),set_sha256=hashlib.sha256(repr(sorted(expected)).encode()).hexdigest(),call=s))
 for i in range(4):
  p=historical(H981/f'inputs/whole{i}.in');p.update(cap=30);ans=read(H981/f'answers/whole{i}.json')
  for arm in [2,3]:
   hs,s=naming(f'anneal_full{i}_arm{arm}',p,arm);assert len(hs)==1 and hs[0]['w']==ans['w']and hs[0]['q']==ans['q'];truths.append(dict(case=i,arm=arm,call=s))
 for fault,label in [(3,'wrong_action_table'),(4,'dropped_forced_card'),(5,'language_acceptance_leak')]:
  p=historical(H981/'inputs/whole0.in');ans=read(H981/'answers/whole0.json');p.update(cap=1,dom=[[v]for v in ans['w']],fault=fault)
  if fault!=4:p['q']=ans['q']
  hs,s=naming('anneal_fault'+str(fault),p,3);assert not any(h['q']==ans['q']and h['w']==ans['w']for h in hs);faults.append(dict(fault=label,caught=True,call=s))
 write(R/'ANNEAL_CONTROLS1030.json',dict(status='PASS',reduced=rows,truths=truths,faults=faults,complete='P1 exact all-key/all-plaintext sets on12 partial-crib physical controls; no language threshold prunes legal names'))
 clock('stage3_complete',reduced=12,truths=8,faults=3)
if __name__=='__main__':controls()
