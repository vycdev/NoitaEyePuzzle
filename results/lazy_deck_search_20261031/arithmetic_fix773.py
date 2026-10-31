print('773_ARITHMETIC_STABILITY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
p=ROOT/'BRANCHING_ARITHMETIC.json';old=p.read_bytes();(ROOT/'generated/BRANCHING_ARITHMETIC_initial.json').write_bytes(old)
s=ROOT/'arithmetic773.py';text=s.read_text().replace("1-(1-q*s)**a","-math.expm1(a*math.log1p(-q*s)) if q*s<1 else 1.");s.write_text(text)
r=read('REPAIRS.json');r.append(dict(kind='logic',number=1,affected='DESCRIPTIVE branching independence arithmetic only',description='For N83, literal1-(1-q*s)^A lost tiny probabilities to cancellation. Replace by stable expm1/log1p. Preserve original receipt; regenerate deterministic arithmetic. Native decoder, all random/landscape measurements, seed streams, thresholds and verdicts are unchanged; fresh full-size beam samples remain ungenerated.',fresh_redraw='Full-size diagnostic seeds773800000+ were not generated; no stochastic affected table exists.'));save('REPAIRS.json',r)
# Exercise low-probability recurrence against a high-precision independent calculation.
from decimal import Decimal,localcontext
checks=[]
with localcontext() as c:
 c.prec=120
 for exponent in [2,8,18,40,80]:
  x=10.**-exponent;reference=float(1-(1-Decimal(10)**(-exponent))**27);stable=-math.expm1(27*math.log1p(-x));assert abs(stable-reference)<=1e-14*reference;checks.append(dict(exponent=exponent,reference=reference,stable=stable))
save('ARITHMETIC_STABILITY_CONTROL.json',checks)
