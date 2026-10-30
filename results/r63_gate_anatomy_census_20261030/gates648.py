#!/usr/bin/env python3
"""Frozen gate predicate and finite pre-pilot unit fixtures; no cohort scoring."""
import json
from pathlib import Path

def gates(row):
 floors={k:row[k]>=v for k,v in [('passages',18),('extras',13),('closures',69),('noncommuting',119),('triangle_agreements',25)]}
 floors['closures'] &= row['closure_status']!='UNKNOWN'
 floors['triangle_agreements'] &= row['triangle_failures']==0
 j=all(floors.values()); b=45<=row['S2']<=95
 h,o=row['early_hits'],row['early_opp']; a=None if not o else 144*h<=6*o
 h,o=row['late_hits'],row['late_opp']; d=None if not o else 144*h>=8*o
 r=b and a is True and d is True
 return {'floors':floors,'J5':j,'B':b,'A':a,'D':d,'R':r,'C5':j and r,'J6':j and row['max_offsets']>=4,'C6':j and row['max_offsets']>=4 and r}

def fixture(**kw):
 x=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=3,S2=45,early_hits=6,early_opp=144,late_hits=8,late_opp=144); x.update(kw); return x

def test():
 tests={}
 for s in (44,45,95,96):
  assert gates(fixture(S2=s))['B']==(45<=s<=95)
 tests['S2 boundaries']=True
 assert gates(fixture())['R'] and not gates(fixture(early_hits=7))['R'] and not gates(fixture(late_hits=7))['R']
 assert gates(fixture(early_opp=0))['A'] is None and not gates(fixture(early_opp=0))['R']
 assert gates(fixture(late_opp=0))['D'] is None and not gates(fixture(late_opp=0))['R']
 tests['occupancy boundaries and zero denominators']=True
 assert not gates(fixture(triangle_agreements=24))['J5'] and gates(fixture(triangle_agreements=25))['J5'] and not gates(fixture(triangle_failures=1))['J5']
 assert not gates(fixture(closures=68))['J5'] and gates(fixture(closures=69))['J5'] and not gates(fixture(closure_status='UNKNOWN'))['J5']
 assert gates(fixture(max_offsets=3))['J5'] and not gates(fixture(max_offsets=3))['J6'] and gates(fixture(max_offsets=4))['J6']
 tests['graph floor boundaries conflict UNKNOWN offset']=True
 def table(rows):
  vals=[gates(x) for x in rows]; n=sum(x['C5'] for x in vals); j=sum(x['J5'] for x in vals); r=sum(x['R'] for x in vals)
  return (j,r,n, (n,j) if j else None,(n,r) if r else None)
 j0={'passages':17}; r0={'S2':44}
 p=[fixture(),fixture(**j0),fixture(**r0),fixture(**(j0|r0))]
 q=[fixture(**j0),fixture(**j0),fixture(**r0),fixture(**r0)]
 assert table(p)==(2,2,1,(1,2),(1,2)) and table(q)==(2,2,0,(0,2),(0,2)) and table([])==(0,0,0,None,None)
 tests['identical marginals different intersection and empty table']=True
 return tests
if __name__=='__main__':
 out={'scope':'isolated predicates only; not the final consumer or census','checks':test()}
 Path('results/r63_gate_anatomy_census_20261030/GATE_FIXTURES.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print(json.dumps(out))
