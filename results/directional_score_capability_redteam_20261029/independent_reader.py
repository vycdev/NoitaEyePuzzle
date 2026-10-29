#!/usr/bin/env python3
"""Separate standard-library reader for numerical rank and identity verification."""
import bisect,json,math
from pathlib import Path

def verify(path,expected,cal):
 try: o=json.loads(Path(path).read_text())
 except (OSError,ValueError): return 'MISSING_OR_CORRUPT'
 if set(o)!=set(expected): return 'DISCREPANCY'
 for arm,want in expected.items():
  rows=o[arm]
  if len(rows)!=len(want):return 'DISCREPANCY'
  for r,(ident,raw,expected_score) in zip(rows,want):
   if r['id']!=ident or r['raw']!=raw:return 'DISCREPANCY'
   s=r['score']
   if s is None:
    if expected_score is not None or r['numerator'] is not None:return 'DISCREPANCY'
    continue
   if expected_score is None or abs(s-expected_score)>1e-12:return 'DISCREPANCY'
   ordered=sorted(cal); num=1+len(ordered)-bisect.bisect_left(ordered,s);den=len(cal)+1
   if r['numerator']!=num or r['denominator']!=den or r['detected']!=(num/den<=.01):return 'DISCREPANCY'
 return 'COMPLETE'
