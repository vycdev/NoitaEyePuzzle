"""Projected unary schedules checked against exhaustive tick enumeration."""
from lt1105_legality import *
from lt1105_independent import schedule_domains,scalar_fact_domain

def main():
 clock('legality_controls_before');rows=[];rng=random.Random(1105010500)
 for i in range(12):
  m=member((0,1),(i%2,),7,2);m['switch']=2+i%2;pt=[[rng.randrange(2) for _ in range(4)] for _ in range(2)];sig=list(range(7));rng.shuffle(sig);ct=encode(m,pt,sig)
  if i%3==2:ct[0][1]=ct[0][0]
  want=set()
  for flat in itertools.product([0,1],repeat=8):
   ss=[list(flat[:4]),list(flat[4:])];dd=schedule_domains(m,ct,ss)
   if all(dd.values()):want.add(flat)
  e=enumerate_schedules(m,ct,cap=30);actual={tuple(sum(s,[])) for s in e['schedules']};assert e['status']=='COMPLETE' and actual==want
  inv=invert(m,ct,cap=5);assert (inv['status']=='OPEN')==bool(want) and inv['status'] in ['OPEN','DEAD']
  coords=[(0,0),(1,1),(1,3)];fast=fact_domain(m,coords);simple=scalar_fact_domain(m,coords);assert fast==simple
  rows.append(dict(case=i,schedules=len(want),EMPTY=not want,exhausted_binary_ticks=256,CP_projection_same=True,fact_DP_same=True))
 write(R/'LEGALITY_CONTROLS1105.json',dict(status='PASS',rows=rows,unary_vs_full='Unary schedules intentionally omit AllDifferent among distinct glyphs; exact full decoder retains the injection. No unary OPEN is a completed legal naming or recovery result.',CP_SAT=cp_model.__file__,threads=1));clock('legality_controls_complete',packets=12);checkpoint('validate exact unary tick projection against exhaustive reduced schedules')
if __name__=='__main__':main()
