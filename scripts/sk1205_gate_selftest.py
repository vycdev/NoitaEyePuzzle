"""Workflow contract checks only: no gate plant, Eye read or solver call."""
from sk1205_gate import *
def main(log=True):
 if log:clock('stage4_contract_test')
 positive=[dict(success=True,correct=1027)]*4;neg=[dict(success=False,correct=None)];nulls=[dict(status='UNSAT',readable=False)]*4
 assert decide(positive,nulls)['status']=='PASS'
 assert decide(positive[:3]+neg,nulls)['status']=='PASS'
 assert decide(positive[:2]+neg*2,nulls)['status']=='FAIL'
 assert decide(positive,nulls[:3])['status']=='FAIL'
 assert decide(positive,nulls[:3]+[dict(status='SAT',readable=True)])['status']=='FAIL'
 assert decide(positive,[dict(status='CAPPED',readable=False)]*4)['status']=='PASS'
 # The public frozen letter-free ties are invariant under all A27/A30
 # source-label bijections, irrespective of source language or tau values.
 sk=read(R/'SKELETON1205.json')['levels'];checks=[]
 for host in('M1-6','CARRY','A30'):
  ip=read(G/f'inputs/supplied_{host}.json');o=read(G/f'outputs/supplied_{host}.json');c=ip['config'];q,sel=select(o,c,ip['ct'],sk['S2']);check(q,c,ip['ct'],sk['S2']);checks.append(dict(host=host,selected=sel['selected'],physical_replay=True,ties_preserved=True))
 write(R/'GATE_CONTRACT_TEST1205.json',dict(status='PASS',gate_rule_cases=6,selector_checks=checks,no_gate_credit=True,no_Eye_read=True,scope='Gate decision truth table and actual supplied-key selector/replay; not an owner gate or unknown-key power result.'))
 print('GATE_CONTRACT_PASS',flush=True)
if __name__=='__main__':main()
