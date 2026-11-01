"""Exact formatting adapter: same integer sum, coefficient recurrence."""
from common787 import *
import decimal
def exact_tail(w,l):
 d=w+l
 if not d:return '1'
 coefficient=math.comb(d,w);numerator=coefficient
 for k in range(w,d):coefficient=coefficient*(d-k)//(k+1);numerator+=coefficient
 with decimal.localcontext()as c:c.prec=35;return str(decimal.Decimal(numerator)/(decimal.Decimal(2)**d))
def proof():
 checked=0
 for d in range(129):
  for w in range(d+1):
   coefficient=math.comb(d,w);n=coefficient
   for k in range(w,d):coefficient=coefficient*(d-k)//(k+1);n+=coefficient
   assert n==sum(math.comb(d,k)for k in range(w,d+1));checked+=1
 stored=0
 for stage in ['pilot','main']:
  z=read(G/'tables'/(stage+'_tables.json'))
  for comparison,v in z['comparisons'].items():
   for ep,p in v.items():assert exact_tail(p['wins'],p['losses'])==p['p_exact_decimal'];stored+=1
 write(D/'TAIL_FORMAT_EQUIVALENCE.json',dict(exhaustive_small_pairs=checked,stored_full_cohort_tails=stored,values_changed=0,formatting_repairs=1,reason='Replace repeated math.comb calls by the identical exact binomial-coefficient recurrence for empty replays; the original full main table was built by the initial sum.'))
