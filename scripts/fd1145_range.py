"""The zero-digit theorem also covers consecutive A25..A31 input ranks."""
from fd1145_models import *
def run():
 clock('stage5_range_extension_before');rows=[]
 for case,(A,N) in enumerate([(9,1),(10,2),(11,1),(12,2),(13,1),(13,2)]):
  def ds(g):return [g//9,g//3%3,g%3]
  source_hist={tuple(sorted(sum((ds(g) for g in p),[]))) for p in itertools.product(range(A),repeat=N)}
  yes=no=0
  for c in itertools.product(range(27),repeat=N):
   digits_=sum((ds(g) for g in c),[]);literal=tuple(sorted(digits_)) in source_hist;criterion=digits_.count(0)>=N;assert literal==criterion
   yes+=literal;no+=not literal
  rows.append(dict(case=case,base=3,A=A,N=N,complete_sources=A**N,complete_targets=27**N,SAT=yes,UNSAT=no,zero_count_matches_complete_source_digit_multisets=True))
 # Boundary faults: below b^(d-1), sufficiency need not hold; at the first
 # zero-free rank the necessity fails. The theorem interval is not enlarged.
 assert [0,2,2]==[8//9,8//3%3,8%3] and all([13//9,13//3%3,13%3])
 zeros=[digits(g).count(0) for g in range(32)];assert all(z>=1 for z in zeros[:31]) and zeros[31]==0
 write(R/'INPUT_ALPHABET_EXTENSION1145.json',dict(status='PROVED_BEFORE_EYE',source_alphabets='Every consecutive rank alphabet A=25..31, including EnglishA27andFinnishA30, under the same canonical base5 rank embedding.',proof='All ranks0..30contain0: the first zero-free rank is31=111base5. Every alphabet with A>=25includes0..24, which represents every pair of free low digits with a high0. Thus zero_count>=N remains necessary and sufficient for arbitrary digit transposition for all25<=A<=31. Arbitrary named source alphabets or unknown125-entry input codebooks are outside this result.',small_complete_instances=rows,boundaries='For A24the singleton target24=044 has a zero but no source rank24; for A32rank31=111has nozero. Do not extrapolate to either.',source_private_fixture_reads=0))
 clock('stage5_range_extension_complete',instances=6)
if __name__=='__main__':run()
