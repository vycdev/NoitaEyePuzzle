"""Exact finite row-pair census settles the HILL5 k2 COUNT stop."""
from fv1148_models import *
from fractions import Fraction

def main():
 clock('stage2_k2_exact_upper_before');x=read(G/'k2count.json');assert x['ordered_independent_pairs']==(5**6-1)*(5**6-5)==sum(x['histogram'].values())
 S=sum(int(c)*int(r)**24 for r,c in x['histogram'].items());C=math.prod(5**6-5**i for i in range(2,6));num=C*S*729;den=83**49;lg=math.log10(num)-math.log10(den);assert num<den
 # Six complete reduced fields/lengths compare the very same high-row
 # exclusion/projection bound against literal full image counts.
 reduced=[];q=3;n=2;A=2;keys=[reshape(list(z),[n]*n) for z in itertools.product(range(q),repeat=n*n) if rank(reshape(list(z),[n]*n),q)==n]
 for H in range(2,8):
  exact=0;bound=0;B=H//2;rem=H%2
  for M in keys:
   imgs={tuple(mv(M,list(a),q)) for a in itertools.product(range(A),repeat=2)};reach_count=sum(all(y<2 for y in c) for c in imgs);proj=len({c[0] for c in imgs if c[0]<2});exact+=reach_count**B*(proj if rem else 1);bound+=reach_count**B*(A*A if rem else 1)
  assert exact<=bound
  reduced.append(dict(H=H,keys=len(keys),exact_prefix_survivor_numerator=exact,upper_bound_numerator=bound,denominator=2**H,assertion='exact<=bound',scope='EveryGL2(F3)matrix,A2sourceand2-outputrange. Two high coordinates are wholeglyphs in this dimension; oddlastprojectionisboundedbythe4sourcepairs.'))
 hist=x['histogram'];receipt=dict(status='PASS_EXACT_COUNTGATE_REJECTION',ordered_independent_pairs=x['ordered_independent_pairs'],all_nonzero_rows=15624,all_source_blocks=729,full_GL6_count=gl(6,5),completions_per_independent_high_pair=C,allowed_source_block_count_histogram=hist,sum_R24=str(S),expected_keys49_upper=dict(numerator=str(num),denominator=str(den),log10=lg),proof='For every forwardmatrixM, take its two high-output-digit rows(v,w). Invertibility makes them independent. For each of729legal sourcepairs, outputglyph<83requiresbothhighdigits!=4. LetR(v,w)countthesepairs, ignoringtheadditionalhigh3restrictions. Eachcomplete2cellblockhasatmostRimagesinside83^2. First49has24completeblocksandonepartialblockwithatmost729images. For each orderedindependent(v,w), exactlyC=product_i=2..5(5^6-5^i)GL6matricescompleteit. Therefore E49<=C*729*sum_(v,w)R^24/83^49. This is an exact nonconstant block-reach sum upper bound, not Rbar^24. Nativebitsetcensusenumeratesall244046880pairs; dependentmultiplesareexcluded.',reduced_instances=reduced,bulk=pin(G/'k2count.json'),native=pin(ROOT/'scripts/fv1148_k2count.cpp'))
 write(R/'HILL5_K2_COUNT_CERT1148.json',receipt)
 r=read(R/'COUNTGATE1148.json');r['status']='COMPLETE';row=next(z for z in r['rows'] if z['model']=='HILL5' and z.get('k')==2);row['prior_loose_E49_upper_log10']=row['expected_keys49_upper_log10'];row['expected_keys49_upper_log10']=lg;row['status']='COUNTGATE_REJECT_E49_CERTIFIED_ROW_PAIR_SUM';row['reason']='Even the exact finite row-pair upper bound is below1.';row['stronger_count_certificate']=pin(R/'HILL5_K2_COUNT_CERT1148.json');r['qualification']='Certified bounds admit QTRIFID125andHILL5k3. Exact finite upper bounds prove E49failure forHILL5k2andHILL83k2. No averaged conditional reach or key independence approximation.';write(R/'COUNTGATE1148.json',r)
 clock('stage2_k2_exact_upper_complete',E49_upper_log10=lg);checkpoint('stage2 prove HILL5 k2 COUNT failure by exhaustive 244million row-pair bound')

if __name__=='__main__':main()
