"""Exact finite counting only; no random draws or Eye inputs."""
from common import *
from itertools import combinations,permutations,product
from collections import defaultdict
def emit(D,h,last,a,k,guard=True):
 N=len(D);q=(sum(h)-a)%2 if k else a;P=list(D)
 if guard and last in P[:2]:j=P.index(last);P[j],P[2]=P[2],P[j]
 return P[q]
def action(N,a):
 p=list(range(N));p[a],p[2]=p[2],p[a];return tuple(p)
def pull_tick(X,a,b,k):
 D,E,h,j,l,m=X;c=emit(D,h,l,a,k);d=emit(E,j,m,b,k)
 U=action(len(D),a);V=action(len(E),b)
 return (tuple(D[u] for u in U),tuple(E[u] for u in V),(h+(a,))[-(k-1):] if k else (), (j+(b,))[-(k-1):] if k else (),c,d),c==d
def analytic_tick(X,a,b,k):
 D,E,h,j,l,m=X;N=len(D);ID=[D.index(v) for v in range(N)];delta=tuple(ID[E[p]] for p in range(N));v=ID[l] if l>=0 else -1;w=ID[m] if m>=0 else -1
 q=(sum(h)-a)%2 if k else a;r=(sum(j)-b)%2 if k else b
 x=2 if q==v else q;y=delta[2] if delta[r]==w else delta[r];return x==y
def loc_tick(X,a,b,k):
 # A second state representation: face -> position; emission is inverse lookup.
 L,R,h,j,last,other=X;sites=[(sum(h)-a)%2,(sum(j)-b)%2] if k else [a,b];out=[];new=[]
 for loc,prev,q,v in [(L,last,sites[0],a),(R,other,sites[1],b)]:
  p=list(loc)
  if prev>=0 and p[prev]<2:z=p.index(2);p[z],p[prev]=p[prev],2
  out.append(p.index(q));u=action(len(loc),v);iu=[u.index(z) for z in range(len(u))];new.append(tuple(iu[t] for t in loc))
 return (new[0],new[1],(h+(a,))[-(k-1):] if k else (), (j+(b,))[-(k-1):] if k else (),*out),out[0]==out[1]
def mask_dp(N,k,tick,edits=None):
 d=tuple(range(N));h=(0,)*(k-1) if k else ();states={(d,d,h,h,-1,-1):1};den=1;peak=1
 target=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
 for t,z in enumerate(target,1):
  unequal=not z if edits is None else t in edits
  pairs=[(0,1),(1,0)] if unequal else [(0,0),(1,1)];den*=len(pairs);new=defaultdict(int)
  for X,n in states.items():
   for a,b in pairs:
    Y,e=tick(X,a,b,k)
    if e==z:new[Y]+=n
  states=new;peak=max(peak,len(states))
 support=defaultdict(int)
 for X,n in states.items():support[sum(a!=b for a,b in zip(X[0],X[1]))]+=n
 return dict(numerator=sum(states.values()),denominator=den,probability=sum(states.values())/den,peak_states=peak,final_support_counts=dict(sorted(support.items())))
def main():
 clock('1 before exhaustive exact checks');checks=0;support_cells=0
 for N in range(2,10):
  for m in range(N+1):
   path=set(range(m))
   for s in range(N+1):
    subsets=list(combinations(range(N),s));n=sum(not(path&set(v)) for v in subsets);want=math.comb(N-m,s) if s<=N-m else 0
    assert n==want;support_cells+=1
    assert Fraction(n,len(subsets))==Fraction(want,math.comb(N,s))
 # Exhaust every relative permutation, every last-face location and every reader
 # for N<=9. Distinct face names cancel, so D=identity loses no cases.
 guard_cells=0
 for N in range(3,10):
  for delta in permutations(range(N)):
   for v in range(-1,N):
    for q in range(2):
     left=list(range(N));right=list(delta)
     if v in left[:2]:p=left.index(v);left[p],left[2]=left[2],left[p]
     if v in right[:2]:p=right.index(v);right[p],right[2]=right[2],right[p]
     predicted=(2 if q==v else q)==(delta[2] if delta[q]==v else delta[q])
     assert (left[q]==right[q])==predicted;guard_cells+=1
 # Every common continuation through length6, all local S3 discrepancies,
 # all synchronized register states, each k and each N through9.
 suffix_cells=0
 for N in range(3,10):
  for k in [0,2,3,4,5,6]:
   for h in product(range(2),repeat=k-1 if k else 0):
    for p in permutations(range(3)):
     D=tuple(range(N));E=p+tuple(range(3,N));X=(D,E,h,h,-1,-1)
     for word in product(range(2),repeat=6):
      state=X
      for a in word:
       expected=analytic_tick(state,a,a,k);state,e=pull_tick(state,a,a,k);assert expected==e;checks+=1
      suffix_cells+=1
 full=[]
 for N in range(3,10):
  for k in [0,2,3,4,5,6]:
   a=mask_dp(N,k,pull_tick);b=mask_dp(N,k,loc_tick);assert a==b;full.append(dict(N=N,k=k,**a))
 global action
 old_action=action
 def hidden_action(N,a):
  p=list(range(N));x,y=(3,4) if a==0 else (4,5);p[x],p[y]=p[y],p[x];return tuple(p)
 action=hidden_action
 escape=mask_dp(6,4,pull_tick,{25,33});escape2=mask_dp(6,4,loc_tick,{25,33});assert escape==escape2
 eight=[]
 for pairs in [((0,2),(2,3)),((0,1),(1,3)),((0,3),(3,4)),((2,3),(3,4)),((0,2),(1,3))]:
  def fixture_action(N,a):
   p=list(range(N));x,y=pairs[a];p[x],p[y]=p[y],p[x];return tuple(p)
  action=fixture_action
  x=mask_dp(5,4,pull_tick);y=mask_dp(5,4,loc_tick);assert x==y;eight.append(dict(actions=pairs,**x))
 action=old_action
 iid=[dict(s=s,p13=(1-s/83)**13) for s in range(84)]
 distinct=[dict(s=s,p13=math.comb(70,s)/math.comb(83,s) if s<=70 else 0) for s in range(84)]
 # Same support, different placement: two moved nonreader sites are invisible
 # to the entire fixed-reader path; two moved reader sites are always visible.
 s2fixed=1;s2moved=0
 iid_mask=[dict(s=s,p=(s/83)**8*(1-s/83)**17) for s in range(84)]
 save('THEORY_CHECKS.json',dict(status='PASS',support_subset_cells=support_cells,guard_permutation_cells=guard_cells,suffix_paths=suffix_cells,suffix_ticks=checks,full_mask_DP_cells=full,eight_unequal_input_fixtures=eight,mismatches=0,iid_uniform_threshold_s_max=max(z['s'] for z in iid if z['p13']>=.05),distinct_uniform_support_threshold_s_max=max(z['s'] for z in distinct if z['p13']>=.05),iid=iid,distinct_path=distinct,iid_fixed_support_full_mask_max=max(iid_mask,key=lambda z:z['p']),iid_full_mask_verdict='OBSTRUCTION under iid fixed-support read reference only: no s has probability >=1e-3.',hidden_action_full_mask_escape=escape,same_support_counterexample=dict(N=5,s=2,R=[0,1],common_actions='identity or swap(3,4)',delta_nonreader='(3,4)',delta_reader='(0,1)',P13_nonreader=s2fixed,P13_reader=s2moved),verdict='ESCAPE conditional: support alone cannot exclude 13-runs; TC1 guarantees <=16 after four unequal ticks, not after all eight.',full_mask_scope='iid common binary letters on equal blocks, uniform unequal pairs on the two four-tick blocks; fixed local swap actions, two independent exact DP representations; no claim about natural TC8 likelihood'))
 clock('1 exhaustive exact checkpoint')
if __name__=='__main__':main()
