"""Pack remaining authorized HEAVYMOVE controls/rungs into at most two workers.

This scheduling helper changes no solver settings or inputs. It avoids leaving
one slot idle on the odd null call if Stage3 is authorized by the75% result.
"""
from hw1321_run import *
def run():
 clock('tail_before');assert read(R/'PILOT.json')['passes']>=2
 jobs=[job('wide_'+p,p,fraction=0 if p=='shuffle'else .75)for p in ('l_en','l_fi','shuffle')]
 allowed=read(R/'KNOWN75.json')['passes']>=3
 if allowed:jobs += [job('p50_'+p,p,fraction=.5)for p in ('w4_en0','w4_en1','w4_fi0','w4_fi1')]+[job('fresh_'+p,p)for p in ('fresh_en','fresh_fi')]
 batch('TAIL',jobs);data=read(R/'TAIL.json')
 for name,predicate in [('CONTROLS',lambda t:t.startswith('wide_')),('STAGE3',lambda t:not t.startswith('wide_'))]:
  rows=[r for r in data['rows']if predicate(r['tag'])];unrun=[j['tag']for j in jobs if predicate(j['tag'])and j['tag']not in {r['tag']for r in rows}]
  status='COMPLETE'if not unrun else'TIME_LIMIT'
  if name=='STAGE3'and not allowed:status='SKIPPED_RULE'
  dump(name,dict(status=status,rows=rows,passes=sum(r['pass_rule']for r in rows),unrun=unrun,reason='75% did not reach3/4'if name=='STAGE3'and not allowed else data.get('reason'),schedule='Two slots; null may overlap an authorized50% plant. No solver or success-rule change.'))
 clock('tail_checkpoint')
if __name__=='__main__':run()
