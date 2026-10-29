#!/usr/bin/env python3
import json,sys,hashlib
from pathlib import Path
from fractions import Fraction
import study

def audit(path):
 p=Path(path); rows=json.loads((p/'selected.json').read_text()); main=json.loads((p/'main.json').read_text()); sel=json.loads((p/'selection.json').read_text()); d=study.design(); indices=[170*i//19 for i in range(20)]
 assert sel=={'indices':indices,'cases':[list(d[i]) for i in indices]}
 assert [x['case'] for x in rows]==sel['cases'] and len(rows)==20
 assert [x['case'] for x in main]==[[7,2,7,0,k,3] for k in range(3)]
 for row in rows+main: study.validate_row(row); assert row['short_words']==row['keys']*(row['case'][1]**4)
 seal=json.loads((p/'seal.json').read_text())
 assert set(seal)=={'selection.json','selected.json','main.json'}
 for name,digest in seal.items(): assert hashlib.sha256((p/name).read_bytes()).hexdigest()==digest
 comp=json.loads((p/'comparison.json').read_text()); base=main[0]
 target=list(zip(comp['targets']['survival'],comp['targets']['early_reader'],comp['targets']['late_reader']))
 for row,m,ts,agree in zip(main,comp['measures'],target,comp['agreement']):
  den=row['denominator']; bd=base['denominator']
  sv=[Fraction(x,den) for x in row['survival_sums']]
  delta=[[Fraction(row['occupancy_sums'][t][j],den)-Fraction(base['occupancy_sums'][t][j],bd) for j in range(3)] for t in range(32)]
  avg=lambda rng,j: sum((delta[t][j] for t in rng),Fraction())/len(rng)
  mean=sum((sv[l-1] for l in study.LENS),Fraction())/18
  assert [Fraction(x) for x in m['survival_by_tick']]==sv
  assert [[Fraction(x) for x in z] for z in m['delta_by_lag']]==delta
  assert [Fraction(x) for x in m['early_delta']]==[avg(range(4),j) for j in range(3)]
  assert [Fraction(x) for x in m['late_delta']]==[avg(range(16,32),j) for j in range(3)]
  assert Fraction(m['mean_survival'])==mean
  assert agree==[mean==Fraction(ts[0]),avg(range(4),1)==Fraction(ts[1]),avg(range(16,32),1)==Fraction(ts[2])]
 return True
if __name__=='__main__': print('PASS' if audit(sys.argv[1]) else 'FAIL')
