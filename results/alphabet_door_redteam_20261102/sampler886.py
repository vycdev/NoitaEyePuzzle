"""Fresh independently constructed frozen law; the sampler accepts no text."""
from common886 import *
from functools import lru_cache
LIB=C.CDLL(str(G/'native886.dylib'))
LIB.sample886.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint32,C.c_int]+[C.c_void_p]*3
LIB.cipher886.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*4+[C.c_void_p]*2
def ints(xs):return(C.c_int*len(xs))(*xs)

@lru_cache(None)
def ways(left,k,previous,first):
 if k<0 or k>left:return 0
 if not left:return int(k==0 and not(previous and first))
 return ways(left-1,k,0,first)+(ways(left-1,k-1,1,first)if not previous else 0)
def natural_bank(A,rng):
 # Uniform independent subset of the labeled 83-cycle, then uniform cyclic name.
 choices=[ways(82,A,0,0),ways(82,A-1,1,1)];first=int(rng.randrange(sum(choices))>=choices[0]);out=[0]if first else[];prev=first;k=A-first
 for p in range(1,83):
  zeros=ways(82-p,k,0,first);ones=ways(82-p,k-1,1,first)if not prev else 0
  bit=int(rng.randrange(zeros+ones)>=zeros)
  if bit:out.append(p);k-=1
  prev=bit
 assert k==0
 z=rng.randrange(A);return out[z:]+out[:z]
def gap_bank(A,rng):
 gaps=([2]+[3]*6+[5]*3+[4]*12)if A==22 else([2]*2+[3]*5+[4]*16)
 assert A in (22,23)and len(gaps)==A and sum(gaps)==83
 rng.shuffle(gaps);p=rng.randrange(83);R=[]
 for g in gaps:R.append(p);p=(p+g)%83
 return R
def build(A,route,tag,natural=False):
 rng=random.Random(seed('bank',tag,A,natural));R=natural_bank(A,rng)if natural else gap_bank(A,rng);B=set(R)
 extra=[p for p in range(83)if p not in B];rng.shuffle(extra);region=set(R+extra[:41-A])
 # All frozen banks are independent under +1, so P is empty. K0P support:
 # first14 canonical frame sites in regionF and first13 in its complement.
 assert all((p+1)%83 not in B for p in R)
 F=sorted(region)[:14];N=[p for p in range(83)if p not in region][:13]
 actions=(C.c_int*(83*A))();pairs=(C.c_int*(16*A))();attempts=(C.c_int*A)()
 proposal_seed=seed('actions',tag,A,route,natural)&0xffffffff
 LIB.sample886(ints(R),A,ints(F),len(F),ints(N),len(N),proposal_seed,int(route=='W'),actions,pairs,attempts)
 deck=list(range(83));random.Random(seed('deck',tag,A)).shuffle(deck)
 return dict(deck=deck,read=R,bank_gaps=[(R[(a+1)%A]-R[a])%83 for a in range(A)],S=[(p+1)%83 for p in range(83)],actions=[list(actions[a*83:(a+1)*83])for a in range(A)],tapes=[list(pairs[a*16:(a+1)*16])for a in range(A)],core_attempts=list(attempts),route=route,spare=next(p for p in range(83)if p not in B),d=3,window=3,WF=F,WN=N,regionF=sorted(region),proposal_seed=proposal_seed,law='natural'if natural else'ALPHA',sampler_text_reads=[],build_status='BUILT')
def encrypt(k,texts,guard=True):
 R=ints(k['read']);F=ints(k['S']);U=ints(sum(k['actions'],[]));D0=ints(k['deck']);out=[];tot=[0,0]
 for s in texts:
  c=(C.c_int*len(s))();counts=(C.c_int*2)();status=LIB.cipher886(ints(s),len(s),D0,R,F,U,len(k['read']),k['d'],k['spare'],int(guard),c,counts)
  assert status==0,('adjacent_double',status)
  out.append(list(c));tot=[a+b for a,b in zip(tot,counts)]
 return out,tot
def audit(k):
 R=k['read'];A=len(R);B=set(R)
 assert len(B)==A and k['S']==[(p+1)%83 for p in range(83)],'bank distinctness/frame'
 actual=[(R[(a+1)%A]-R[a])%83 for a in range(A)]
 assert sum(actual)==83,'bank circumference'
 if 'bank_gaps'in k:assert sum(k['bank_gaps'])==83 and k['bank_gaps']==actual,'omitted bank gap'
 if k.get('law')=='ALPHA':assert sorted(actual)==sorted(([2]+[3]*6+[5]*3+[4]*12)if A==22 else([2]*2+[3]*5+[4]*16)),'bank gap law'
 assert sorted(k['deck'])==list(range(83))
 for a,U in enumerate(k['actions']):
  assert sorted(U)==list(range(83))
  assert not (B&{U[p]for p in R})if k['route']=='W'else R[a]not in{U[p]for p in R},'legality'
 assert not k.get('sampler_text_reads'),'sampler read text'
 return True
