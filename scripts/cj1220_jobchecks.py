"""Finite checks of the job's menu verdict and local Eye-access boundary."""
from cj1220_common import *
from cj1220_job import report,main as jobmain

def main():
 cases=[]
 def rows(n,real='SAT',decoy='UNSAT'):
  return {f'{kind}_{i}':dict(kind=kind,index=i,status=real if kind=='real'else decoy)for i in range(n)for kind in ('real','decoy')}
 for n,want in ((3,'NO_MENU_EXCESS'),(4,'MENU_EXCESS')):
  z=report(rows(n),[None]*(2*n),'TEST',START.isoformat());assert z['MENU_EXCESS']==want;cases.append(dict(check=f'{n}real_hits',pass_=True))
 q=rows(4);q['decoy_2']['status']='CAPPED';z=report(q,[None]*8,'TEST',START.isoformat());assert z['complete_equal_prefix']==2 and z['MENU_EXCESS']=='NO_MENU_EXCESS';cases.append(dict(check='cap_blocks_complete_prefix',pass_=True))
 q=rows(4);del q['decoy_2'];z=report(q,[None]*8,'TEST',START.isoformat());assert z['complete_equal_prefix']==2;cases.append(dict(check='unrun_pair_blocks_prefix',pass_=True))
 q=rows(4);q['decoy_0']['status']='SAT';z=report(q,[None]*8,'TEST',START.isoformat());assert z['MENU_EXCESS']=='NO_MENU_EXCESS';cases.append(dict(check='decoy_hit_reduces_excess',pass_=True))
 try:jobmain()
 except AssertionError as e:assert 'accepted long-job copy'in str(e)
 else:raise AssertionError('Local Eye branch was admitted')
 cases.append(dict(check='source_clone_Eye_branch_rejected_before_input',pass_=True))
 write(R/'JOB_CHECKS1220.json',dict(status='PASS',checks=cases,synthetic_only=True,Eye_bytes_read=False))
 print('PASS',len(cases),'job semantics and Eye-access checks')

if __name__=='__main__':main()
