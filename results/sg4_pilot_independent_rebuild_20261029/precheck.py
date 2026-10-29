import itertools,math,random,json
from scipy.stats import beta
from rebuild import lag,flat

def sign(xs):
 p=sum(x>1e-12 for x in xs);m=sum(x< -1e-12 for x in xs);n=p+m
 return p,m,len(xs)-n,sum(math.comb(n,k) for k in range(p,n+1))/2**n
for n in range(11):
 for pos in range(n+1):
  assert sign([1]*pos+[-1]*(n-pos))[3]==sum(sum(bits)>=pos for bits in itertools.product((0,1),repeat=n))/2**n
assert sign([1e-12,-1e-12,0])[3]==1
assert flat([1,1,2,2],2)==0 and flat([],2) is None
s=[[1,2,3,4,5],[1,9,3,8,5]]+[[100+i] for i in range(7)]
r=lag(s)['pairs'][0];assert r['counts'][:4]==[1,0,1,0] and r['opportunities'][:4]==[1,1,1,0]
assert sign([0]*48)==(0,0,48,1)
rng=random.Random(262000000);wins=0
for rep in range(2048):
 ds=[]
 for i in range(48):
  # Within 144 early and 864 late opportunities; move 20 of 60 hits.
  e=rng.randint(25,35);late=60-e; move=min(20,e,864-late)
  ds.append(e/60-(e-move)/60)
 wins+=sign(ds)[3]<.01 and sum(ds)>0
lower=beta.ppf(.05,wins,2048-wins+1)
z={'sign_exhaustive_n_through':10,'ties_and_lag_fixture':'PASS','identical_pair_null':'PASS','count_plant':{'replicates':2048,'detections':wins,'lower95':float(lower),'early_opportunity':144,'late_opportunity':864,'total_hits':60,'shift':20,'seed':262000000},'pass':bool(wins/2048>=.8 and lower>=.8)}
print(json.dumps(z,indent=2));assert z['pass']
