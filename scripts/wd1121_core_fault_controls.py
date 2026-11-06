"""Proved negative controls and empty-positive check of the core oracle."""
from wd1121_core_controls import *
def main():
 clock('core_fault_controls_before');rows=[];m='CUBIC';n=5
 for fam in ['ADD','AFFINE','BANK','SCALE']:
  books=catalogue(m,fam,n,2)[:3];facts=[dict(id=0,edge=[0,0,0,0],occurrences=[])]
  with CoreServer(m,books,facts,n,3) as s:o=s.check([0],10)
  expected=brute_facts(m,facts,books,n);ind=[core_check(m,facts,D,10,n,3,literal=True)['status'] for D in books]
  assert not expected and o['status']=='UNSAT' and all(x=='UNSAT' for x in ind)
  rows.append(dict(family=fam,type='same_identity_chart_equal_glyph_nonzero_step',hidden=len(books),server=o['status'],independent=ind,exhaustive_sat=expected,premise='Allstepsnonzero;equalglyphsintheonebijectivechartforcezerostep.'))
 books=[(1,),(2,)];facts=[dict(id=i,edge=[i,(i+1)%3,0,0],occurrences=[]) for i in range(3)]
 with CoreServer(m,books,facts,n,3) as s:
  for subset in [[0,1,2],[0,1],[]]:
   sub=[facts[i] for i in subset];expected=brute_facts(m,sub,books,n);o=s.check(subset,10);ind=[core_check(m,sub,D,10,n,3,literal=True)['status'] for D in books];assert o['status']==('SAT' if expected else 'UNSAT') and ('SAT' in ind)==expected and 'CAPPED' not in ind
   rows.append(dict(type='two_hidden_single_step_triangle' if subset else 'empty_subset_positive',subset=subset,hidden=2,server=o['status'],independent=ind,exhaustive_sat=expected,premise='Aclosedthreeedgewalksums3or6,neither0mod5. DeleteoneedgeorallfactsforSAT.'))
 write(R/'CORE_FAULT_CONTROLS1121.json',dict(status='PASS',comparisons=len(rows),rows=rows,scope='Independentnegative/deletion/emptypositivecases supplement the36legal-packet/subsetchecks; completedbeforeEyeaccess.'))
 clock('core_fault_controls_complete',comparisons=len(rows));checkpoint('core oracle proved-negative deletion and empty-positive controls')
if __name__=='__main__':main()
