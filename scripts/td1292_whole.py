"""Whole-text diagnostics at each language's first observed deck failure.

This stronger-input diagnostic is declared before its own inputs/calls. It
does not tune the frozen1283 decoder or supply fresh recovery-gate credit.
"""
from td1292_run import *

def run():
 clock('additional_whole_before')
 stages=read(R/'STAGES.json');rows=read(R/'SUMMARY.json')['rows']
 failures={lang:min((r['p'] for r in rows if r['language']==lang and r['kind']=='plant' and r['known_letters']==766 and not r['success']),default=None) for lang in ('en','fi')}
 targets=sorted({n for n in failures.values() if n is not None})
 done={r['p'] for r in rows if r['kind']=='plant' and r['known_letters']==1027}
 targets=[n for n in targets if n not in done]
 plan=dict(frozen_utc=utc(),first_failing_deck_by_language=failures,additional_targets=targets,reason='The first EN and FI failures can occur at different decks; test whether supplying every letter clears each observed break.',protocol=pin(R/'PROTOCOL.json'),code=pin(Path(__file__)),cap=CAP,workers=2,gate_credit=0)
 dump('ADDITIONAL_WHOLE_PLAN',plan)
 for n in targets:
  clock('additional_whole_deck_before',p=n)
  assert LIMIT-clock('additional_whole_budget',p=n)>CAP+300,'TASK_TIME_LIMIT'
  tags=[]
  for lang in ('en','fi'):
   tag=f'p{n}_{lang}_100';base=f'p{n}_{lang}_75'
   p=read(G/'inputs'/(base+'.json'));ans=read(G/'answers'/(base+'.json'));p['crib']=ans['plaintext']
   assert not (G/'outputs'/(tag+'.json')).exists()
   write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);tags.append(tag)
  seal=launch_batch(tags);rows+=grade(tags,seal);dump('SUMMARY',dict(rows=rows))
  stages.update(first_failing_deck_by_language=failures,additional_whole_decks=targets);dump('STAGES',stages)
  clock('additional_whole_deck_after',p=n)
  # Explicitly stage this owned diagnostic before the standard owned checkpoint.
  subprocess.run(['git','add','--','scripts/td1292_whole.py'],check=True)
  checkpoint('language-specific whole-text diagnostic deck '+str(n))
 clock('additional_whole_complete')

if __name__=='__main__':run()
