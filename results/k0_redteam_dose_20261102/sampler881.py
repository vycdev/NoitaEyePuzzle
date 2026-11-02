from common881 import *
import numpy as np
from scipy.stats import fisher_exact,ks_2samp
from conditional881 import Conditional
from checkA881 import fast_actions,normalize
from rebuild881 import encode,order

def run():
 clock('A_sampler_before');tic=time.monotonic();rng=np.random.default_rng(seed('sampler-permutations'));fresh=[];saved=[]
 LANE1=Path('/Users/vycdev/code/NoitaEyePuzzle')
 for line in (LANE1/'results/k0_arc_bridge_20261102/generated/law_keys/keys.jsonl').open():
  q=json.loads(line);k=normalize(q['keys']['K0Q_FIXED']);k['attempts']=k['core_attempts'];saved.append(k)
 for A in (27,30):
  c=Conditional(A)
  for j in range(64):
   t=881310000+2*j+(A==30);k=c.draw(random.Random(seed('sampler-frame',t)));k=fast_actions(k,t);k['span']=c_span(k)
   fresh.append(k)
 with(G/'fresh_sampler_keys.jsonl').open('w')as f:
  for k in fresh:f.write(canon(k)+'\n')
 tests={};summary={}
 for A in (27,30):
  aa=[k for k in fresh if len(k['read'])==A];bb=[k for k in saved if len(k['read'])==A]
  for name,fun in [('WF',lambda k:len(k.get('WF',k.get('dial',{}).get('WF',[])))),('WN',lambda k:len(k.get('WN',k.get('dial',{}).get('WN',[])))),('span',c_span),('proposal_attempts',lambda k:sum(k['attempts']))]:
   a=[fun(k)for k in aa];b=[fun(k)for k in bb];p=float(ks_2samp(a,b).pvalue);tests[f'{A}_{name}']=p;summary[f'{A}_{name}']=dict(new=[min(a),float(np.median(a)),max(a)],old=[min(b),float(np.median(b)),max(b)])
  accepted=A*64;na=sum(sum(k['attempts'])for k in aa);nb=sum(sum(k['attempts'])for k in bb)
  tests[f'{A}_acceptance']=float(fisher_exact([[accepted,na-accepted],[accepted,nb-accepted]]).pvalue);summary[f'{A}_acceptance']=dict(new=[accepted,na],old=[accepted,nb])
  # A whole-key is the sampling unit. For each named letter compare its 83
  # action-vs-frame indicator marginals jointly by an exact-label permutation
  # Monte Carlo quadratic-distance statistic. No per-site independence claim.
  masks=np.empty((2047,128),np.float64)
  for j in range(len(masks)):
   masks[j]=0;masks[j,rng.choice(128,64,replace=False)]=1/64
  masks-=1/128
  for a in range(A):
   X=np.array([[u!=s for u,s in zip(k['actions'][a],k['S'])]for k in aa+bb],np.float64)
   obs=np.square(X[:64].mean(0)-X[64:].mean(0)).sum();perm=4*np.square(masks@X).sum(1);p=(1+int(np.count_nonzero(perm>=obs-1e-12)))/2048;tests[f'{A}_letter_{a}_action_marginals']=p
  for group,label in [(aa,'new'),(bb,'old')]:
   guards=0
   for j,k in enumerate(group):
    pt=[random.Random(seed('sampler-guard-source',A,j,t)).randrange(A)for t in range(1027)];_,g=encode(pt,k);guards+=g
   summary[f'{A}_{label}_guards']=guards
  tests[f'{A}_guard_rate']=float(fisher_exact([[summary[f'{A}_new_guards'],64*1027-summary[f'{A}_new_guards']],[summary[f'{A}_old_guards'],64*1027-summary[f'{A}_old_guards']]]).pvalue)
 write(D/'A_SAMPLER.json',dict(keys=len(fresh),statistics=len(tests),tests=tests,summary=summary,passed=all(p>.002 for p in tests.values()),small_exhaustive=read(D/'FIRST_Q_OUTPUT.json')['finite'],p_method='KS frame marginals; two-sample Fisher proposal counts and zero guards; 2047 whole-key label permutations per letter action-vs-S indicator vector. Each test threshold p>.002; all comparisons listed.',seconds=time.monotonic()-tic));checkpoint('A_sampler_complete',comparisons=len(tests),min_p=min(tests.values()))
def c_span(k):
 F=set(k.get('F',k.get('regionF')));p=0;seen=set();nf=0;span=-1
 while p not in seen:
  seen.add(p);span+=1;nf+=p in F
  if nf==14:return span
  p=k['S'][p]
 raise ValueError('Q span')
if __name__=='__main__':run()
