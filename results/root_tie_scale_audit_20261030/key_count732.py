from run732 import *
# Independent finite sum over the shuffle crossing count, also using the
# literal53-bit random.random threshold law authenticated by716.
clock('key_count_crosscheck_before');out=[]
for row in read('THEORY.json')['N83']:
 a=row['A'];n=83;g=n-a;h=min(a,g);counts={}
 for label,c in [('nominal',F(7836693,500000000)),('literal53',F(json.loads((S716/'DERIVATION.json').read_text())['key_crossing_probability']))]:
  wg=2*(1-c)/F(n*(g-1));wx=c/F(n)*(F(1,a)+F(1,g));z=1-a*wx;q=wg/z;q0=(1-(g-1)*wg-a*wx)/z;J=2*q0*q+(g-2)*q*q
  result=F(0)
  for k in range(h+1):
   p=math.comb(h,k)*c**k*(1-c)**(h-k);both=k*(k-1);per_root=F(a*(a-1)-both,a*g)+F(both,a)*J;result+=p*per_root
  counts[label]=result
 assert counts['nominal']==F(row['exact'])
 out.append(dict(A=a,N=n,nominal_exact=str(counts['nominal']),literal53_exact=str(counts['literal53']),literal53_mean=float(counts['literal53']),literal_minus_nominal_exact=str(counts['literal53']-counts['nominal']),absolute_difference=float(abs(counts['literal53']-counts['nominal'])),nominal_closed_form_equal=True))
save('N83_KEY_COUNT_CROSSCHECK.json',dict(status='PASS',rows=out,method='Independent exact Binomial sum over allK, not Monte Carlo. Same F=A,m1 extension. Literal uniform-draw threshold probability comes from authenticated716 DERIVATION.',checkpoint=clock('key_count_crosscheck_complete')))
