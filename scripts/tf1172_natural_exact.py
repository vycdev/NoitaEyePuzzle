"""Repeat the two prose controls at the exact1169 590/600second settings.

Preserve the initial budget-parameter mistake; do not call this a new fresh
four-case gate. Solver outputs are sealed together before the repeated grade.
"""
from tf1172_common import *
from tf1172_reference import encrypt,public_charts
from tf1172_prefilter import Prefilter
from tf1172_run import control
OPEN=[24,24,24,5,9,5,20,20,20]

def main():
 clock('stage1_exact_budget_recheck_before')
 if not(R/'NATURAL_C12_INITIAL1172.json').exists():write(R/'NATURAL_C12_INITIAL1172.json',read(R/'NATURAL_C12.json'))
 write(R/'BUDGET_REPAIR1172.json',dict(reason='Archived1169gate inputs use590solver seconds with600supervisor cap. Initial1172harness used600/603 and108supplied cells rather than the archived91cell C12rung. All initial natural calls finished before590seconds, but the exact internal setting is restored and the same seeds are repeated before Eye use.',exact_C12_crib_lengths=[12,12,12,5,9,5,12,12,12],exact_C12_supplied_cells=91,menu_supplied_cells=108,old_gate_input=pin(ROOT/'generated/m100_1169/inputs/gate_TOFFOLI19_C12_0.json'),frozen_solver_seconds=590,frozen_child_cap=600,raised_control_solver_seconds=890,raised_control_cap=900,new_four_case_gate_credit=0,answers_already_revealed_in_initial_two_case_diagnostic=True,optional_legality_total_cap=300,optional_inner_seconds=290,optional_raised_control_total_cap=450))
 outputs=[];timings=[]
 for case in range(2):
  ans=read(G/'answers'/f'natural{case}.json');true=[r[:min(12,OPEN[b])]for b,r in enumerate(ans['plaintext'])]
  for kind in ['plant','null']:
   ct=ans['ciphertext']if kind=='plant'else read(G/'inputs'/f'natural{case}_null_source.json')['ct'];pre=Prefilter(ct).run(true)if kind=='plant'else None
   if pre is not None:assert pre['status']=='PASS'
   tick=time.monotonic();z=control(dict(name='TOFFOLI19',ct=ct,crib=true,horizons=True),f'exact_natural{case}_{kind}',600,900);elapsed=time.monotonic()-tick
   row=dict(case=case,kind=kind,status=z['status'],primary_status=z['primary_status'],output=z['effective_output'],exact_internal_limit=590,child_cap=600)
   outputs.append(row)
   if kind=='plant':timings.append(dict(case=case,prefilter=pre,status=z['primary_status'],pipeline_seconds=elapsed+pre['seconds'],output=z['effective_output'],exact_gate_budget=True,supplied_cells=91))
   write(R/'NATURAL_EXACT_PROGRESS1172.json',dict(rows=outputs))
 write(R/'NATURAL_EXACT_OUTPUT_SEAL1172.json',dict(rows=outputs,utc=dt.datetime.now(dt.timezone.utc).isoformat(),all_four_before_repeated_grade=True))
 graded=[]
 for row in outputs:
  ans=read(G/'answers'/f'natural{row["case"]}.json');z=read(ROOT/row['output']['path']);ct=ans['ciphertext']if row['kind']=='plant'else read(G/'inputs'/f'natural{row["case"]}_null_source.json')['ct'];g=dict(row)
  if z['status']=='SAT':
   assert encrypt(z['plaintext'],z['key'],z['sigma'],public_charts())==ct,'FAILED_CONTROL_REENCRYPTION';g['exact_reencryption']=True
   if row['kind']=='plant':
    diffs=[dict(body=b,cell=t,planted=a,recovered=c)for b,(x,y)in enumerate(zip(ans['plaintext'],z['plaintext']))for t,(a,c)in enumerate(zip(x,y))if a!=c];g.update(correct=1027-len(diffs),total=1027,success=row['primary_status']=='SAT'and len(diffs)<=20,residuals=diffs,joint_equivalence_certificate=True)
   else:g['text']=[''.join(ABC[a]for a in r)for r in z['plaintext']]
  elif row['kind']=='plant':g.update(correct=0,success=False)
  graded.append(g)
 successes=sum(r.get('success',False)for r in graded);nulls=[r['status']for r in graded if r['kind']=='null'];write(R/'NATURAL_C12.json',dict(successes=successes,total=2,rows=graded,nulls=nulls,label='CONDITIONAL_ON_SOURCE'if successes==0 else'NATURAL_SOURCE_CHECK',exact_gate_budget=True,supplied_cells=91,crib_lengths=[12,12,12,5,9,5,12,12,12],new_owner_gate_credit=0,initial_run_preserved=pin(R/'NATURAL_C12_INITIAL1172.json'),scope='Two new fixed-seed source cases; repeated at590internal/600outer after a pre-Eye harness correction. No new fresh4case gate claim.'))
 menu_timings=[]
 for case in range(2):
  ans=read(G/'answers'/f'natural{case}.json');true=[r[:12]for r in ans['plaintext']];pf=Prefilter(ans['ciphertext']);tick=time.monotonic();pre_result=pf.run(true);assert pre_result['status']=='PASS';z=control(dict(name='TOFFOLI19',ct=ans['ciphertext'],crib=true,horizons=True),f'exact_menu_true{case}',600,900);elapsed=time.monotonic()-tick
  if z['status']=='UNSAT':raise RuntimeError('FAILED_CONTROL: true108cell menu crib UNSAT')
  menu_timings.append(dict(case=case,prefilter=pre_result,status=z['primary_status'],pipeline_seconds=elapsed,output=z['effective_output'],exact_gate_budget=True,supplied_cells=108))
 pre=read(R/'PREFILTER1172.json');pre['initial_true_entry_times']=pre['true_entry_times'];pre['C12_91cell_true_times']=timings;pre['true_entry_times']=menu_timings;pre['exact_gate_budget']=dict(solver_seconds=590,supervisor_seconds=600);write(R/'PREFILTER1172.json',pre)
 clock('stage1_exact_budget_recheck_complete',successes=successes,nulls=nulls)
if __name__=='__main__':main()
