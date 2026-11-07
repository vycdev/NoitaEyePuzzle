"""Exact random survivor expectations for reduced puzzle-key constraints."""
from ra1156_common import *
from ra1156_sources import GROUPS
COPY_EQ=[(bs[i],ss[i],bs[j],ss[j],34) for bs,ss in GROUPS for i in range(len(bs)) for j in range(i+1,len(bs))]
def occupancy(n,A,H):
 # Exact numerator: sum_(k<=A) (n)_k S(H,k).
 st=[0]*(A+1);st[0]=1
 for h in range(H):st=[0]+[k*st[k]+st[k-1] for k in range(1,A+1)]
 fall=1;num=0
 for k in range(A+1):
  if k:fall*=n-k+1
  num+=fall*st[k]
 return num,n**H

def run():
 n=83;K=math.factorial(n)**2*n**6;bits=math.log2(K);rows=[]
 for H in [49,1027]:
  cells=[(b,t) for b,k in enumerate(L) for t in range(k)][:H];ix={p:i for i,p in enumerate(cells)};p=list(range(H))
  def root(i):
   while p[i]!=i:i=p[i]
   return i
  for b,s,c,t,k in COPY_EQ:
   for j in range(k):
    if (b,s+j) in ix and (c,t+j) in ix:p[root(ix[b,s+j])]=root(ix[c,t+j])
  C=len({root(i) for i in range(H)});rank=H-C
  for A in [27,30]:
   num,den=occupancy(n,A,H);cn,cd=occupancy(n,A,C)
   rows.append(dict(constraint='SUPPORT'+str(A),cells=H,paid_reduced_bits=bits,support_set_bits=math.log2(math.comb(n,A)),extended_set_key_bits=bits+math.log2(math.comb(n,A)),expected_reduced_survivors_log10=math.log10(K)+math.log10(num)-math.log10(den),expected_extended_set_survivors_log10=math.log10(K*math.comb(n,A))+H*math.log10(A/n),exact_probability_numerator_digits=len(str(num)),exact_probability_denominator_digits=len(str(den))))
  rows.append(dict(constraint='COPY_EQUALITIES_ONLY',cells=H,components=C,equality_rank=rank,paid_reduced_bits=bits,expected_reduced_survivors_log10=math.log10(K)-rank*math.log10(n)))
  num,den=occupancy(n,27,C);rows.append(dict(constraint='COPY_WITH_SUPPORT27',cells=H,components=C,equality_rank=rank,paid_reduced_bits=bits,expected_reduced_survivors_log10=math.log10(K)+math.log10(num)-H*math.log10(n)))
 old=next(x for x in read(ROOT/'results/famdiv3b_1153_20261106/ROTOR_COUNTGATE1153.json')['rows'] if x['id']=='FORWARD_R1_NONE_ODOMETER')
 write(R/'COUNTING1156.json',dict(status='EXACT_EXPECTATION_BY_LINEARITY',coordinate_key_count=str(K),coordinate_paid_bits=bits,named_A27_paid_bits=old['paid_bits'],rows=rows,proof='For each fixed reduced key, the inverse transform maps iid83glyph cells independently to uniform83contacts. Support probability is sum (83)_k*S(H,k)/83^H. Copy equalities have rankH-C and contribute83^-(H-C); additionally require at mostAcontacts among Ccomponents. Sum over reduced keys, with no key-event independence assumption. A27bank names are removed, so keys are2permutations and8relative dials, divided by83^2free boundary translations. Extended set keys additionally pay choose(83,A), overcounting when fewer thanAcontacts occur. Full nine-body key cost is retained at49, even though unobserved dials do not affect that prefix. COUNTGATE1141 and1153 named-key prices remain unchanged.'))
if __name__=='__main__':run()
