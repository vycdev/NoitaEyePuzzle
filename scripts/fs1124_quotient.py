"""Finite lifting of each fresh R4 quotient control to every source naming."""
from fs1124_controls import *
def main():
 clock('stage1_quotient_audit_before');control=read(R/'CONTROLS1124.json');assert control['status']=='PASS';rows=[]
 for row in control['reduced']:
  p=read(ROOT/row['artifact']['path'])
  if p['rung']!='R4':continue
  params={k:p[k] for k in ['model','n','A','switch']};params.update(rung='R3',ct=p['ciphertext']);obj=run_child('exhaustive',f'quotient_lift{row["i"]}',30,**params);assert obj['status']=='COMPLETE';ordered=keys(obj);base=read(G/f'outputs/reduced{row["i"]}_exhaustive.result.json');representatives=keys(base);lift={}
  for (q,sigma,dd),pt in representatives.items():
   for perm in itertools.permutations(range(p['A'])):
    rename={a:j for j,a in enumerate(perm)};lift[q,sigma,tuple(dd[a] for a in perm)]=[[rename[a] for a in body] for body in pt]
  assert lift==ordered
  rows.append(dict(i=row['i'],A=p['A'],representatives=len(representatives),ordered_keys=len(ordered),orbit_size=math.factorial(p['A']),sets_equal=True,ordered_stream=obj['all_keys']))
 write(R/'QUOTIENT1124.json',dict(status='PASS',rows=rows,proof='DistinctDentries make source-label permutation action free. Sorting picks one representative of every A!orbit; q and physical naming are unchanged. Every fresh reduced R4set is lifted and compared with every ordered nonzero distinctD.'))
 clock('stage1_quotient_audit_complete',comparisons=len(rows));checkpoint('supplement fresh R4 full source-name orbit lifting audit')
if __name__=='__main__':main()
