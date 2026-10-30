from common704 import *
def memory(arm,a,A):return (2*a)%(2*A-7) if arm=='EDGE_FOLD' and A>=4 else a
def enc(w,arm,N,A,state=(0,0)):
 q,h=state;z=[]
 for a in w:z.append((q+a)%N);q,h=(q+a+memory(arm,h,A)+1)%N,a
 return z,(q,h)
def dec(w,arm,N,A):
 q=h=0;z=[]
 for x in w:
  a=(x-q)%N;assert a<A;z.append(a);q,h=(q+a+memory(arm,h,A)+1)%N,a
 return z
def reachable(arm,N,A):
 seen={(0,0)};todo=[(0,0)]
 for q,h in todo:
  for a in range(A):
   z=((q+a+memory(arm,h,A)+1)%N,a)
   if z not in seen:seen.add(z);todo.append(z)
 return seen
def partition_closure(N,d):
 p=list(range(N))
 def root(x):
  while p[x]!=x:x=p[x]
  return x
 for x in range(N):p[root(x)]=root((x+d)%N)
 return len({root(x) for x in range(N)})
def run():
 clock('prime_scope_before');out=[]
 for arm in ARMS[:2]:
  for N,A in ([(5,2),(7,3),(11,5),(83,27),(83,30)] if arm=='EDGE_SUM' else [(5,4),(7,4),(11,5),(83,27),(83,30)]):
   states=reachable(arm,N,A);assert len(states)==N*A
   adjacency=[(memory(arm,h,A)+b+1)%N for h in range(A) for b in range(A)];assert 0 not in adjacency
   g=[(a+memory(arm,a,A))%N for a in range(A)];collisions=[(a,b) for a in range(A) for b in range(a) if g[a]==g[b]]
   # Every fixed exact length t>=2(N-1) reaches h=0 at all q.
   witnesses=[];t=2*(N-1)
   for k in range(N):
    w=[1,0]*k+[0]*(t-2*k);z,state=enc(w,arm,N,A);witnesses.append(state)
   assert {q for q,h in witnesses if h==0}==set(range(N))
   phases={str(p):[] for p in range(1,13)}
   for p in range(1,13):
    for residue in range(p):
     length=t+(residue-t)%p
     labels={enc([1,0]*k+[0]*(length-2*k)+[0],arm,N,A)[0][-1] for k in range(N)}
     assert labels==set(range(N));phases[str(p)].append(len(labels))
   words=chars=0
   if N<83:
    for length in range(7):
     for w in itertools.product(range(A),repeat=length):
      z,_=enc(w,arm,N,A);assert dec(z,arm,N,A)==list(w);assert all(x!=y for x,y in zip(z,z[1:]));words+=1;chars+=length
    # Exhaust all reachable state pairs and every two-letter common suffix.
    for q,h in states:
     for r,j in states:
      delta=(r-q+memory(arm,j,A)-memory(arm,h,A))%N
      for a in range(A):
       _,x=enc([a],arm,N,A,(q,h));_,y=enc([a],arm,N,A,(r,j));assert x[1]==y[1] and (y[0]-x[0])%N==delta
       for b in range(A):assert (enc([b],arm,N,A,y)[0][0]-enc([b],arm,N,A,x)[0][0])%N==delta
   pair_components=[partition_closure(N,d) for d in range(1,N)];assert set(pair_components)=={1}
   onset={}
   for a in range(A):
    for b in range(a):
     x,_=enc([a,0,0,0],arm,N,A);y,_=enc([b,0,0,0],arm,N,A)
     expected=2 if g[a]==g[b] else 'INF';assert (x[2:]==y[2:])==(expected==2)
     onset[str(a)+','+str(b)]=expected
   s0=None
   if memory(arm,1,A)!=memory(arm,0,A):
    # (0,1) is reachable from reset by 0^(N-2),1.
    prefix=[0]*(N-2)+[1];assert enc(prefix,arm,N,A)[1]==(0,1)
    x,_=enc([0]*(N+1),arm,N,A);y,_=enc([0]*(N+1),arm,N,A,(0,1))
    assert x[0]==x[N] and y[0]!=y[N];s0=dict(right_prefix=prefix,common_suffix=[0]*(N+1),same_left_label=x[0],right_images=[y[0],y[N]])
   out.append(dict(arm=arm,N=N,A=A,reachable_states=len(states),reachable_edges=N*A*A,adjacent_displacement_range=[min(adjacency),max(adjacency)],g=g,g_collisions=collisions,isolated_fork_pairs=A*(A-1)//2,onset2_pairs=len(collisions),infinite_onset_pairs=A*(A-1)//2-len(collisions),settling=1 if s0 else 0,s0_counterexample=s0,word_scope=dict(max_length=6,words=words,characters=chars) if N<83 else 'algebraic and all reachable edges; no finite-word extrapolation',static_output_block_pair_closures=pair_components,time_support_witnesses=phases,exact_length_full_support_from=t,state_blocks='N fibers of r=q+f(h), size A: r advances by g(a)+1; these are register-state blocks, not static-output label blocks'))
 save('PRIME_SCOPE.json',dict(status='PASS',rows=out,quantifiers='Every injective static L, all legal letters, all finite prefixes and continuations, specified reset state. Toy checks fixed declared law/alphabet, not arbitrary machines/all possible keys.',N83_eligibility={'EDGE_SUM':'ELIGIBLE_NO_OUTPUT_LOCK','EDGE_FOLD':'ELIGIBLE_NO_OUTPUT_LOCK'},passage_maps='Honest equal-input substrings after one common input have global maps L C^delta L^-1. These commute and compose additively. Incidental canonical isomorphs need not be these maps; no universal exclusion of all detected NC floors follows.'))
 clock('prime_scope_checkpoint')
if __name__=='__main__':run()
