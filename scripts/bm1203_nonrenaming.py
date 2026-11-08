"""Strong reduced separating puzzles under arbitrary source/glyph renamings.

A source-letter permutation maps a constant source string to another constant
string. For that reduced source class, all AF parameters collapse exactly to
P,k,one site x in0..82, and one tau in0..2. Arbitrary common glyph naming is
quotiented by the complete equality pattern of the49-cell ciphertext. All sites
are legal because shared c ranges over all83 values. No Eye or language input.
"""
from bm1203_models import *
def pattern(v):
 d={};return tuple(d.setdefault(x,len(d))for x in v)
def path(name,P,k,x,tau):
 return [rankperm(name,(t+(tau if t else 0))%P+P*k)[x]for t in range(49)]
def main():
 clock('nonrenaming_independent_constant_source_audit');baseline=set();tested=0
 for P,k,x,tau in itertools.product([13,17,19,23],range(16),range(83),range(3)):
  baseline.add(pattern(path('PROUHET13',P,k,x,tau)));tested+=1
 rows=[]
 for cfg in read(R/'BASEMEM1203.json')['designs']:
  witness=None;examined=0
  for P,k,x,tau in itertools.product(cfg['periods'],cfg['ranks'],range(83),range(3)):
   examined+=1;ct=path(cfg['base_name'],P,k,x,tau);pat=pattern(ct)
   if pat in baseline:continue
   key=dict(period=P,rank=k,multiplier=1,power=1,shift=(x-1)%83,offsets=[0]*9,tau=[tau]*27);pt=[[0]*49];sig=list(range(83));assert encode(cfg,key,sig,pt)==[ct]and replay(cfg,key,sig,pt)==[ct]
   witness=dict(period=P,rank=k,site=x,tau=tau,source_class='49copies of one unknown source letter',ciphertext_equality_pattern=list(pat),candidate_key=key,candidate_physical_replay=True,baseline_solutions=0);break
  assert witness,('No strengthened constant-source witness found',cfg['name'])
  rows.append(dict(design=cfg['name'],status='PASS',candidate_settings_examined=examined,witness=witness))
 # Independently literal-replay sixteen fixed baseline cases, including wraps.
 cfg=read(R/'BASEMEM1203.json')['designs'][0]|dict(base_name='PROUHET13',base_id=3)
 for z in range(16):
  P=cfg['periods'][z%4];k=z;x=(17*z+3)%83;tau=z%3;key=dict(period=P,rank=k,multiplier=1,power=1,shift=(x-1)%83,offsets=[0]*9,tau=[tau]*27)
  assert replay(cfg,key,list(range(83)),[[0]*49])==[path('PROUHET13',P,k,x,tau)]
 dump('NONRENAMING1203',dict(status='PASS',rows=rows,baseline_parameter_tuples=tested,baseline_distinct_equality_patterns=len(baseline),independent_baseline_replays=16,scope='One49-cell pre49body; constant-source constraint, all27source names, arbitrary common S83naming, all4AFperiods/all16rawranks/all83sitevalues/all3tauvalues. Source renaming preserves constancy. Baseline uses16ranks, a superset of canonicalS1199six; AFu/e/c affect only x and every x is legal. A missing equality pattern is an actual separating reduced puzzle under every source/glyph renaming, not merely a fixed-naming table comparison.',proof='If the complete alternative encoder family were just a source/glyph relabelling of ProuhetM1-3, its constant-source paths would have the same equality-pattern set. Each legal candidate witness has a pattern absent from the fully exhausted baseline constant-source set. This refutes such renaming. It does not exclude more general reframing or state transformations.',post_pilot_independent_audit=True,model_solver_budgets_inputs_and_verdicts_unchanged=True,Eye_bytes_read=False))
 print('NONRENAMING PASS',tested,len(baseline),[r['candidate_settings_examined']for r in rows],flush=True)
if __name__=='__main__':main()
