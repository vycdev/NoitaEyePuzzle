#!/usr/bin/env python3
"""Deterministic rendering of complete sealed finite tables."""
import json,sys
from fractions import Fraction
from pathlib import Path
p=Path(sys.argv[1]); out=Path(sys.argv[2])
grid=json.loads((p/'grid.json').read_text()); pred=json.loads((p/'predicate.json').read_text()); boundary=json.loads((p/'boundary.json').read_text()); refs=json.loads((p/'reference.json').read_text())
def frac(x): return Fraction(*x)
runs=[r for r in grid if r['physical']['status']=='PASS']
esc=next(r for r in grid if (r['n'],r['pair'],r['reader'],r['law'],r['guard'])==(6,3,'LF4','two',True))
eight=next(r for r in grid if (r['n'],r['pair'],r['reader'],r['law'],r['guard'])==(6,3,'LF4','eight',True))
verdict = 'UNKNOWN/capped' if len(runs)!=len(grid) else ('DISCREPANCY' if any(not r['agreement'] for r in grid) else 'PASS finite agreement')
lines=['# Independent finite table report','',f'Verdict: {verdict}.',f"Rows: {len(grid)}; complete: {len(runs)}; physical/inverse disagreement: {sum(not r['agreement'] for r in grid)}; capped: {len(grid)-len(runs)}.",f"Exact zero cells: {sum(r['physical']['numerator']==0 for r in runs)}.",f"N6 LF4 pair3 two-change guarded: {esc['physical']}.",f"N6 LF4 pair3 eight-change guarded: {eight['physical']}.",f"Guard predicate: {sum(x['cases'] for x in pred)} cases, {sum(x['mismatches'] for x in pred)} mismatches, {sum(x['created'] for x in pred)} created and {sum(x['erased'] for x in pred)} erased equalities.",f"Boundary rows: {sum(map(len,boundary.values()))}; each checks 8192 common words.",f"Reference iid13 5% threshold: {max(x['s'] for x in refs if frac(x['iid13'])>=Fraction(1,20))}; distinct13 threshold: {max(x['s'] for x in refs if frac(x['distinct13'])>=Fraction(1,20))}; mask maximum at s={max(refs,key=lambda x:frac(x['mask_ref']))['s']}.",'']
out.write_text('\n'.join(lines))
