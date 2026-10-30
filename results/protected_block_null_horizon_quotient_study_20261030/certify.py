"""Independent outward certificate for tiny positive-cap underflow and roundoff.
No new source, statistic, horizon, detector, solver or scientific cohort is used.
"""
import json,math
from fractions import Fraction as F
from pathlib import Path
D=Path(__file__).resolve().parent

def build():
 e=json.loads((D/'EXACT.json').read_text());cert=[]
 for c in e['carriers']:
  q=F(c['minimum_positive_q']);fq=min(F(v) for row in c['floor_word_residual_q'] for v in row if F(v)>0)
  assert 100000*min(q,fq)>=1022
  # e^-x <= 2^-floor(x), because ln2 < 1. All carriers have <=3 bodies.
  failure=F(3,2**1022)
  rows=[]
  for row in c['horizons']:
   b=row['certified_absolute_TV_error'];up=math.nextafter(b,math.inf)
   # Raising the binary64 enclosure by one ulp covers 16*failure/Z with Z>=.49.
   assert F.from_float(up)-F.from_float(b)>F(32)*failure/F(49,100)
   rows.append(dict(h=row['h'],certified_TV_upper=up))
  cert.append(dict(carrier=c['name'],positive_cap_failure_upper=str(failure),log2_failure_upper=math.log2(3)-1022,ideal_minimum_positive_q=str(q),floor_minimum_positive_q=str(fq),exact_zero_states=c['zero_completion_q'],enclosures=rows))
 return dict(scope='outward enclosure supplement; no scientific settings or outputs changed',underflow_disclosure='EXACT.cap_approximation_error is binary64 display0 due exp underflow, not an assertion of exact zero. This rational upper and upward-rounded total replace that display in interpretation.',method='3*2^-1022 positive-cap union bound; all-positive ideal and floor shuffle q verified exactly; nextafter total enclosures',carriers=cert,allowance=1e-6,pass_all=all(r['certified_TV_upper']<1e-6 for c in cert for r in c['enclosures']))
if __name__=='__main__':
 z=build();(D/'NUMERICAL_CERTIFICATE.json').write_text(json.dumps(z,indent=2,sort_keys=True)+'\n');print('PASS numerical certificate',z['pass_all'])
