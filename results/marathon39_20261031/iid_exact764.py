print('764_IID_EXACT',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common764 import *
def main():
 t=time.monotonic();clock('iid_exact_descriptive_before');eye=load(ROOT/'results/cross_body_surface_20261031/EYE_CROSS.json');ops=np.array(eye['M']['Op']);rho=-1/82;post=[(i,c)for i,n in enumerate(L)for c in range(OPEN[i],n)]
 variants={}
 for forced in (False,True):
  h=V.R[:,7]+V.R[:,8]-2*V.R[:,9]+(1 if forced else 2);pr=1/83+82/83*np.power(rho,h.astype(float));rawEC=np.bincount(V.B,weights=pr,minlength=35);bounds=[]
  for cell,op in enumerate(ops):
   z=np.sort(pr[V.B==cell]);bounds.append([float(z[:op].sum()),float(z[len(z)-op:].sum())])
  acc=0.
  for k,(i,c)in enumerate(post):
   for j,d in post[k+1:]:
    f=V.fork(i,j)if i!=j else 100000
    height=abs(c-d)if i==j or min(c,d)<f else c+d-2*f+(1 if forced else 2)
    acc+=rho**height
  meanu=1/83+82/83*2*acc/(876*875);EEu=ops*meanu
  variants['fork_distinct'if forced else'760_independent_children']=dict(expected_u=meanu,relative_bias_to_1_over83=83*meanu-1,raw_EC=rawEC.tolist(),M_EC_exact_identity_bounds=bounds,M_EEu=EEu.tolist(),M_bias_bounds=[[float(e-hi),float(e-lo)]for e,(lo,hi)in zip(EEu,bounds)],height='t+u-2f+1'if forced else't+u-2f+2',explanation='Distinct sibling labels at the first fork, sampled without replacement among82 labels other than parent.'if forced else'Historical760 iid proxy: children independent conditional on parent; prescribed nodes may agree at fork.')
 rng=np.random.default_rng(764010200);values=[]
 for k in range(256):
  sq=[[-1]*n for n in L]
  for c,groups in V.GROUPS.items():
   if c==0:
    x=int(rng.integers(83))
    for i in groups[0]:sq[i][c]=x
    continue
   parent=collections.defaultdict(list)
   for g in groups:parent[V.CANON[OFF[g[0]]+c-1]].append(g)
   for siblings in parent.values():
    prev=sq[siblings[0][0]][c-1];choices=[v for v in range(83)if v!=prev];xs=rng.choice(choices,size=len(siblings),replace=False).tolist()
    for g,x in zip(siblings,xs):
     for i in g:sq[i][c]=x
  assert all(all(a!=b for a,b in zip(s,s[1:]))for s in sq)
  assert all(R.lcp(sq[i],sq[j])==f for i,j,f in S.TREE)
  z=V.surface(sq,[]);u=surfmetrics(z)['u'];values.append(dict(C=z['raw']['C'],u=u))
 arr=np.array([z['C']for z in values]);uu=np.array([z['u']for z in values]);formula=variants['fork_distinct'];save('IID_EXACT_FORK_DESCRIPTIVE.json',dict(status='LATE_DESCRIPTIVE',reason='Clarifies the imposed-fork convention after Stage1, while retaining historical independent-child proxy. No verdict, law choice or cipher value changes.',variants=variants,simulation=dict(n=256,seed=764010200,all_no_double=True,all36_forks_exact=True,raw_C_mean=arr.mean(0).tolist(),raw_C_mean_SE=(arr.std(0,ddof=1)/16).tolist(),mean_u=float(uu.mean()),u_mean_SE=float(uu.std(ddof=1)/16),M_EEu_mean=(ops*uu.mean()).tolist(),M_EEu_mean_SE=(ops*uu.std(ddof=1)/16).tolist()),exact_formula='P_equal=1/83+(82/83)*rho^h, rho=-1/82. On the distinct-fork tree h=t+u-2f+1 across branches and abs(t-u) along one lineage. E[u]=ordered-distinct post-opening-pair average of that probability; E[Eu_cell]=Op_cell*E[u].',scope='All four allowed receipts lack direct18-passage mask identities. Fixed cell Op is exact, so E[Eu] is exact. EC retained-pair sum is exact algebra; sharp identity-free bounds are reported per cell. Raw EC and256 exact-fork iid bodies require no additional Eye receipt or body read.',remaining_bias='Removing diagonal self-pairs does not remove adjacent no-double covariance, forced-distinct fork covariance, dependent pair reuse, source/key heterogeneity or the same-block ratio denominator.'))
 checkpoint('iid_exact_descriptive',t,status='LATE_DESCRIPTIVE',relative_bias=formula['relative_bias_to_1_over83'])
if __name__=='__main__':main()
