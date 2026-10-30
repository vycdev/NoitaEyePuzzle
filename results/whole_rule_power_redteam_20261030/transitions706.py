"""Exhaustive count-transition neighbours through the real saved-row finalizer."""
import json
from pathlib import Path
import study706 as s
import analysis685 as a
s.clock('transition_audit_before')
K=[s.row('K0',i,2 if i<12 else 1 if i<200 else 0) for i in range(400)]
N=[s.row('PORTAL41_NULL',i,2 if i==0 else 0) for i in range(100)];count=0
for c in range(257):
 # Number of low values is L=C-E; lower endpoint <=T iff L>=ceil(C/40);
 # upper endpoint >=T iff L<ceil(39*C/40). Neighbours cover both transitions.
 llo=(c+39)//40;lhi=(39*c+39)//40
 es={0,c}
 for L in (llo-1,llo,llo+1,lhi-1,lhi,lhi+1):
  if 0<=L<=c:es.add(c-L)
 for e in sorted(es):
  A=s.rows_counts(c,e);actual=a.arm_verdict(A,K,N);v,parts=s.oracle(A,K,N);assert actual['verdict']==v and actual['band_gate']==parts['band'];count+=1
s.save('TRANSITIONS.json',{'status':'PASS','C_values':257,'actual_arm_finalizer_boundary_and_adjacent_cases':count,'method':'For every C in 0..256, test E at each exact low-count threshold and adjacent values, plus E=0,C. Independent integer rank oracle.'})
s.clock('transition_audit_checkpoint')
