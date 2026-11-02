"""Full-width original-rank windows around96 known random keys.
Ranks use a separate stars-and-bars chain count, not production recursion.
"""
from a30_speed942_native import *
from a30_speed942_equivalence import Old936
from a30_speed942_collect import physical

def rankword(w):
 order=tuple(sorted(range(6),key=lambda j:(w[j],j)));D=[0]
 for i in range(1,6):D.append(D[-1]+int(order[i-1]>order[i]))
 def suffix(d,x):
  k=5-d;q=30-x-(D[5]-D[d]);return 1 if k==0 else math.comb(q+k-1,k)if q>0 else 0
 rank=0;low=0
 for d,j in enumerate(order):
  lower=low+int(d>0 and order[d-1]>j)
  rank+=sum(suffix(d,x)for x in range(lower,w[j]));low=w[j]
 total=math.comb(30-D[5]+5,6)
 return ROUTES.index(order),rank,total

def check():
 e=Engine();rows=[]
 for ri,rule in enumerate(RULES):
  old=Old936(G/'baseline936.dylib')if rule in ('B2','H3')else Engine(G/'baseline939.dylib')
  for i in range(16):
   seed=942020000+ri*100+i;k=sample(30,seed);rng=random.Random(seed);pt=[[rng.randrange(30)for _ in range(n)]for n in L];ct=physical(pt,k,rule);r,rank,total=rankword(k['w']);inp=dict(A=30,ciphertext=ct,labels=[[r,k['mul'],k['off']]]);assert words(30,inp['labels'],[-1]*6)==total
   lo=max(0,rank-37-i);hi=min(total,rank+83+i);a=old.search(inp,rule,[-1]*6,lo,hi);b=e.search(inp,rule,[-1]*6,lo,hi);assert signature(a['hits'])==signature(b['hits']);assert any(h['key']==k and h['plaintext']==pt for h in b['hits'])
   for h in b['hits']:assert physical(ct,h['key'],rule,True)==h['plaintext']and physical(h['plaintext'],h['key'],rule)==ct
   rows.append(dict(rule=rule,seed=seed,route=r,planted_rank=rank,total_words=total,lo=lo,hi=hi,accepted=len(b['hits']),old_and_new_identical=True,planted_key_present=True,key_sha256=digest(k)))
 write(R/'RANK_WINDOWS.json',dict(label='PASS',rows=rows,independent_rank_formula='Stars and bars after subtracting cumulative strict descents',full_width=True));eq=read(R/'ENGINE_EQUIVALENCE.json');eq.update(rank_windows_sha256=sha(R/'RANK_WINDOWS.json'),full_width_planted_rank_windows=len(rows));write(R/'ENGINE_EQUIVALENCE.json',eq)
if __name__=='__main__':stage('stage2_rank_windows',check)
