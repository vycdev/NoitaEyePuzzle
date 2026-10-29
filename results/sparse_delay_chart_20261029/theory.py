from common import *
from fractions import Fraction as F
LENS=[34,33,33,28,30,25,25,27,25,28,28,28,26,33,28,28,28,28]
def run():
 start=clock('Stage1 before exact theory enumeration');assert (OUT/'SELECTION_SEAL.json').exists()
 priority='below-normal priority requested'
 try:os.nice(10)
 except OSError as e:priority='sandbox denied own-process nice: '+str(e)
 subprocess.run(['clang++','-O2','-std=c++17',str(OUT/'theory.cpp'),'-o',str(GEN/'theory')],check=True,env=env())
 with (GEN/'toy_raw.json').open('x') as f:subprocess.run([str(GEN/'theory')],stdout=f,check=True,timeout=1800,env=env())
 z=json.loads((GEN/'toy_raw.json').read_text());assert z['mismatches']==0
 idx={(q['N'],tuple(q['reservoir_sizes']),q['readers'],q['k'],q['w']):q for q in z['cases']};cases=[]
 def frac(x):return [x.numerator,x.denominator]
 for q in z['cases']:
  base=idx[q['N'],tuple(q['reservoir_sizes']),q['readers'],0,q['w']];n=q['key_tapes'];v=dict(q)
  p=sum((F(q['survival_numerators'][L-1],n) for L in LENS),F())/18;v['frozen18_mean_survival']=frac(p);v['frozen18_mean_survival_decimal']=float(p)
  v['occupancy_change']={}
  for field in ['fixed_sum','reader_sum','current_reader_agreements']:
   v['occupancy_change'][field]={}
   for name,lo,hi in [('lag1_4',0,4),('lag17_32',16,32)]:
    delta=F(sum(q[field][lo:hi]),n*(hi-lo))-F(sum(base[field][lo:hi]),base['key_tapes']*(hi-lo));v['occupancy_change'][field][name]=dict(exact=frac(delta),decimal=float(delta))
  cases.append(v)
 save('THEORY.json',dict(status='EXACT CONDITIONAL PASS',parameter_only_law='NOT IDENTIFIED: histories, actions and source required; no distribution-free probability follows from counts alone',frozen_passage_lengths=LENS,source='published length column only; notes/ISOMORPH_SELECTION_MATCHED_20261028.md',cases=cases,total_key_tapes=z['total_key_tapes'],total_word_checks=z['total_word_checks'],total_occupancy_clocks=z['total_occupancy_clocks'],mismatches=0,priority=priority,raw=pin(GEN/'toy_raw.json'),scope='Exact specified toy-law and conditional recurrence; no83-site natural-source probability or guaranteed w-tick guard settling claim'))
 elapsed=clock('Stage1 exact theory checkpoint')-start;assert elapsed<=2700
 return z
if __name__=='__main__':run()
