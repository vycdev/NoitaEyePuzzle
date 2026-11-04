"""A4 skeleton proof checks using only supplied synthetic keys and public masks."""
from m74_1012_common import *
from m74_1012_physical import physical_key,encrypt
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13

def compose(a,b):return tuple(a[x]for x in b)
def inverse(a):
 out=[0]*len(a)
 for i,x in enumerate(a):out[x]=i
 return tuple(out)
def check_pair(pt,ct,readers,moves):
 F=[tuple(range(len(moves[0]))),tuple(range(len(moves[0])))];checks=0
 for t,(a,b)in enumerate(zip(*pt)):
  # Emitted card is F^{-1}(reader), independent of the injective initial naming.
  left=inverse(F[0])[readers[a]];right=inverse(F[1])[readers[b]]
  assert (left==right)==(ct[0][t]==ct[1][t]);checks+=1
  F=[compose(moves[a],F[0]),compose(moves[b],F[1])]
 return checks

def make_mask(A,rng,require=None):
 for attempt in range(200):
  w=[rng.randrange(A),rng.randrange(A),0,0];q=list(range(83));rng.shuffle(q);rs,ini,m=physical_key('M61_A4',w,q,A)
  # Positions contain initial physical sites; this is a different recurrence
  # from check_pair's positions-of-cards map.
  decks=[tuple(range(83)),tuple(range(83))];pt=[[],[]]
  for t,equal in enumerate(MASK):
   if t<24:a=b=rng.randrange(A)
   else:
    choices=[]
    for a in range(A):
     for b in range(A):
      yes=decks[0][rs[a]]==decks[1][rs[b]]
      if yes==equal and (require is None or t!=28 or (a==b)==require):choices.append((a,b))
    if not choices:break
    a,b=rng.choice(choices)
   pt[0].append(a);pt[1].append(b)
   decks=[tuple(decks[0][x]for x in inverse(m[a])),tuple(decks[1][x]for x in inverse(m[b]))]
  if len(pt[0])==49:
   ct=encrypt('M61_A4',w,q,pt,A)
   assert [a==b for a,b in zip(*ct)]==MASK
   n=check_pair(pt,ct,rs,m)
   return dict(A=A,w=w,q=q,text=pt,ct=ct,checks=n,require_equal_at28=require)
 raise AssertionError(('mask witness not found',A,require))

def main():
 clock('stage1_skeleton_before')
 rng=random.Random(1012010000);checks=0;exhaustive=0;faults={}
 # Reduced source words, full83-card physical A4, four selected legal keywords.
 for A in [27,30]:
  for w in [[0,0,0,0],[1,2,0,0],[A-1,A-1,0,0],[A//2,3,0,0]]:
   q=list(range(83));rng.shuffle(q);rs,ini,m=physical_key('M61_A4',w,q,A)
   texts=list(itertools.product(range(2),repeat=5))
   # Encrypt individually once, compare all ordered pair masks by exact recurrence.
   cts=encrypt('M61_A4',w,q,texts,A)
   for i,a in enumerate(texts):
    for j,b in enumerate(texts):
     checks+=check_pair([a,b],[cts[i],cts[j]],rs,m);exhaustive+=1
     f=next((t for t,(x,y)in enumerate(zip(cts[i],cts[j]))if x!=y),5)
     assert a[:f]==b[:f]
     if f<5:assert a[f]!=b[f]
 witnesses=[make_mask(A,rng,r)for A in [27,30]for r in [False,True]]
 # Fault1: omit the required per-body reset. Must break reset-prefix inference.
 A=27;w=[1,2,0,0];q=list(range(83));rs,ini,m=physical_key('M61_A4',w,q,A)
 text=[0,1,0,1,0];correct=encrypt('M61_A4',w,q,[text,text],A);bad=encrypt('M61_A4',w,q,[text+text],A)[0]
 faults['missing_reset']=bad[5:]!=correct[0]
 # Fault2: reverse action composition when checking relative coordinates.
 x=witnesses[0];rs,ini,m=physical_key('M61_A4',x['w'],x['q'],x['A']);F=[tuple(range(83))]*2;wrong=0
 for t,(a,b)in enumerate(zip(*x['text'])):
  eq=inverse(F[0])[rs[a]]==inverse(F[1])[rs[b]]
  wrong+=eq!=MASK[t];F=[compose(F[0],m[a]),compose(F[1],m[b])]
 faults['reversed_composition']=wrong>0
 # Fault3: silently promote postfork ciphertext returns to equal letters.
 faults['return_is_copy']=any(a!=b for a,b in zip(witnesses[0]['text'][0][28:32],witnesses[0]['text'][1][28:32]))
 assert all(faults.values())
 write(G/'SKELETON_WITNESSES1012.json',witnesses)
 fields=[dict(bodies=[0,1,2,3,4,5,6,7,8],start=0,end=2,length=2),dict(bodies=[0,1,2],start=2,end=24,length=22),dict(bodies=[3,4,5,6,7,8],start=2,end=5,length=3),dict(bodies=[4,6,7,8],start=5,end=9,length=4),dict(bodies=[6,7,8],start=9,end=20,length=11)]
 fields +=[dict(bodies=[b],start=OPEN[b],end=SHAPE[b],length=SHAPE[b]-OPEN[b])for b in range(9)]
 assert sum(x['length']for x in fields)==79
 write(R/'SKELETON_CHECK1012.json',dict(passed=True,seed=1012010000,reduced_ordered_pairs=exhaustive,position_equations=checks,mask_witnesses=len(witnesses),mask_witness_sha256=sha(G/'SKELETON_WITNESSES1012.json'),faults=faults,fields=fields,logical_slots=79,expanded_crib_letters=188,raw_eye_parsed=False))
 clock('stage1_skeleton_pass',exhaustive_pairs=exhaustive,checks=checks)
if __name__=='__main__':main()
