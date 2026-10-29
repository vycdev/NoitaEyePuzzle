#!/usr/bin/env python3
"""Finalize only validated complete five-arm groups and compare closed tables."""
import json,sys
from pathlib import Path
from pipeline284 import ARMS,aggregate,compare,validate

def finalize(rows,packets,dest,physical=True):
 ms=validate(packets,rows,physical);groups={}
 for m in ms:groups.setdefault(m['trial'],[]).append(m)
 assert all(len(v)==5 and {x['id'] for x in v}==set(ARMS) for v in groups.values())
 assert all(len({x['source_hash'] for x in v})==len({x['base_key_hash'] for x in v})==1 for v in groups.values())
 summary=aggregate(ms);dest=Path(dest);dest.mkdir(exist_ok=False)
 (dest/'aggregate.json').write_text(json.dumps(summary,indent=2,sort_keys=True,allow_nan=True)+'\n')
 (dest/'REPORT.md').write_text('# Closed screen\n\n'+ '\n'.join(f"- {k}: n={v['n']}, E8={v['E8_median']}, S2={v['S2_median']}, floors={v['six_floor_counts']}" for k,v in summary.items())+'\n')
 return summary

def test(rows,packets,dest):
 a=finalize(rows,packets,dest,False)
 assert compare(a,json.loads((Path(dest)/'aggregate.json').read_text()))==[]
 changed=json.loads(json.dumps(a));changed['TB3']['S2_median']+=1
 assert any(x['failure'] for x in compare(a,changed))
 print('PASS complete finalizer, clean aggregate, report, comparator altered table')
