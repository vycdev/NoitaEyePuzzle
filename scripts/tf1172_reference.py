"""Independent TOFFOLI19 encrypter, written from PROPOSALS1169 before decoder access.

Chart tables are explicit public inputs. Low-bit monomials use INPUT bits.
This module imports no 1169 model, decoder, or grading code.
"""
N=83; PERIOD=19; ALIGN=[54,57,60,50,52,54,56,58,60]
def boolean_gate(x,k):
 assert 0<=x<83 and 0<=k<64
 if x>=64:return x
 out=0;monomial=1
 for j in range(6):
  bit=(x>>j)&1
  out|=(bit^(((k>>j)&1)&monomial))<<j
  monomial&=bit
 return out
def phase_value(a,k,w):
 assert 0<=a<27 and 0<=w<83
 return (boolean_gate(pow(a+1,5,83),k)+w)%83
def encrypt(plaintext,key,sigma,charts):
 assert len(key)==19 and len(sigma)==83 and sorted(sigma)==list(range(83))
 for k,w in key:assert 0<=k<64 and 0<=w<83
 assert len(charts)==len(plaintext)
 out=[]
 for b,body in enumerate(plaintext):
  assert sorted(charts[b])==list(range(83))
  row=[]
  for t,a in enumerate(body):
   phase=(t if t<49 else t-ALIGN[b])%19
   k,w=key[phase];site=phase_value(a,k,w)
   if t>=49:site=charts[b][site]
   row.append(sigma[site])
  out.append(row)
 return out

def prefix_proof():
 # Triangular inversion: x0 from y0, then xj from yj and already known lower x.
 # Thus gate is a permutation on0..63, extended by19 fixed sentinels.
 # gcd(5,82)=1 makes x^5 a permutation ofF83; distinct1..27 bank inputs.
 # Addingw and sigma are permutations. Before49 all bodies share the same
 # phase=t%19, with no chart and no dependence on prior plaintext.
 # Consequently c[b,t]=c[d,t] iff a[b,t]=a[d,t] for every legal key.
 # Taking the conjunction over any prefix length<=49 proves the claim.
 import math
 assert math.gcd(5,82)==1
 for k in range(64):assert len({boolean_gate(x,k)for x in range(83)})==83
 assert len({pow(a+1,5,83)for a in range(27)})==27
 return dict(verdict='PROVED',quantifier='Every legal key, every body pair, prefix length0..49',argument=prefix_proof.__doc__)
prefix_proof.__doc__='Triangular low-input-bit inversion; disjoint sentinel extension; injective fifth-power bank (gcd(5,82)=1); common per-clock shift and permutation sigma, no history or body chart before49. Thus equality is equivalent cellwise, hence for every prefix.'

def public_charts():
 # Public chart definition from m97_1149_models.py, copied after core was sealed.
 import math
 out=[]
 for b in range(9):
  if b==0:out.append(list(range(83)));continue
  exponent=2*b+1
  while math.gcd(exponent,82)!=1:exponent+=1
  out.append([(pow((x+3*b)%83,exponent,83)+b*b)%83 for x in range(83)])
 return out
