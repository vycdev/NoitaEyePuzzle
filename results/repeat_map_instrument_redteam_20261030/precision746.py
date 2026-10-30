"""Report-only arbitrary-integer evaluation of primary exact paired tails."""
from instrument746 import *
from decimal import Decimal,localcontext

def exact_tail(z):
 w,l=z['wins'],z['losses'];m=w+l
 if not m:num=den=1
 else:
  term=math.comb(m,w);num=term
  for k in range(w,m):term=term*(m-k)//(k+1);num+=term
  den=1<<m
 d=math.gcd(num,den);num//=d;den//=d
 with localcontext() as ctx:ctx.prec=45;value=str(Decimal(num)/Decimal(den))
 assert (num*100<den)==(z['p']<.01)
 return {'n':z['n'],'wins':w,'losses':l,'float_p':z['p'],'float_underflow':z['p']==0 and num>0,'decimal_p_45digits':value,'exact_numerator_hex':hex(num),'exact_denominator_hex':hex(den),'exact_p_lt_01':num*100<den,'method':'sum binomial coefficients with arbitrary integers /2^(wins+losses), reduced exactly; decimal is presentation only'}
def main():
 clock('exact_tail_presentation_before');b=load(D/'BAND_VERDICT.json');r=load(D/'REPLICATION.json');out={}
 for name,z in b['conventions'].items():
  out[name]={k:exact_tail(z[k]) for k in ('vs_K0','vs_own_null_in_band_common','own_null_all_common')}
 out['tension']={s:exact_tail(r['frozen_rule_recomputed'][s]['primary']) for s in SCOPES}
 save('EXACT_PRIMARY_TAILS.json',{'status':'DESCRIPTIVE precision supplement, no numerical/logic repair','tails':out,'same_decisions_as_sealed_float_tests':True,'zero_float_is_not_exact_zero':True});clock('exact_tail_presentation_checkpoint')
if __name__=='__main__':main()
