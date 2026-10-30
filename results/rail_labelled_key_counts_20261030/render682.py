#!/usr/bin/env python3
"""Independent serialized table validator and actual Markdown table consumer."""
import json, math
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
from functools import lru_cache
from pathlib import Path
@lru_cache(None)
def match(n,j):
 if j<0 or n<0 or 2*j>n:return 0
 if j==0:return 1
 return match(n-1,j)+(n-1)*match(n-2,j-1)
def logbits(x):
 with localcontext() as c:
  c.prec=100
  return format((Decimal(x).ln()/Decimal(2).ln()).quantize(Decimal('1e-12'),rounding=ROUND_HALF_EVEN),'f')
def render(table):
 if table.get('status')!='CERTIFIED':raise ValueError('status')
 if table.get('definitions')!={'rail_sizes':[41,42], 'deck_size':83,'alphabet_sizes':[27,30],'rounding':'half-even 12 decimal places'}:raise ValueError('definition')
 rows=table.get('rows'); expected={(k,d) for k in (4,6,8) for d in range(4)}
 if not isinstance(rows,list) or len(rows)!=12 or {(r.get('k'),r.get('d')) for r in rows}!=expected:raise ValueError('cells')
 lines=['| Strength k | Fixed delay d | Pairs, 41 / 42 | Actions per letter | Bits per letter | Total bits A=27 | Total bits A=30 |','|---:|---:|---:|---:|---:|---:|---:|']
 for r in sorted(rows,key=lambda t:(t['k'],t['d'])):
  k=r['k']; a=(20*k+20)//41; b=k-a; per=[match(41,a),match(42,b)]; action=per[0]*per[1]; deck=math.prod(range(1,84))
  totals={str(A):str(deck*action**A) for A in (27,30)}
  if r['pairs']!=[a,b] or r['per_rail']!=list(map(str,per)) or r['action_count']!=str(action) or r['action_bits']!=logbits(action) or r['deck_count']!=str(deck) or r['deck_bits']!=logbits(deck) or r['totals']!=totals or r['total_bits']!={z:logbits(int(v)) for z,v in totals.items()}:raise ValueError('row failure')
  lines.append(f"| {k} | {r['d']} | {a} / {b} | {action} | {r['action_bits']} | {r['total_bits']['27']} | {r['total_bits']['30']} |")
 return '\n'.join(lines)+'\n'
if __name__=='__main__':
 p=Path('results/rail_labelled_key_counts_20261030');(p/'TABLE.md').write_text(render(json.loads((p/'TABLE.json').read_text())))
