"""Enforce the frozen capped-negative rule on every final call, including truth."""
from m74g_1014_common import *
def main():
 raw=read(R/'GATE_RESULT1014.json');admissions=[]
 for a in raw['arms']:
  cs=read(G/f'GATE_CONTEXTS_A{a["A"]}_1014.json');emptycaps=[q['summary']['name']for c in cs for q in c['calls']if not q['witnesses']and not q['summary']['exhaustive']]
  full=all(len(c['calls'])==408 for c in cs)
  passed=a['recoveries']>=3 and not a['negative_keys']and not a['negative_caps']and not emptycaps and full
  admissions.append(dict(A=a['A'],passed=passed,campaign_passed=a['passed'],empty_unresolved_caps=emptycaps,full_grid=full,rule='Frozen1012/1014: every final empty capped call fails gate, including an empty truth call. No retries/regrading of solver outputs.'))
  assert not passed or a['passed']
 write(R/'GATE_ADMISSION1014.json',dict(arms=admissions,all_frozen_output_grids_recounted=True))
 print(canon(admissions),flush=True)
if __name__=='__main__':main()
