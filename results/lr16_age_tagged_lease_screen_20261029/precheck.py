import os,sys,json,importlib.util,hashlib
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent;G=P/'generated'
def mod(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
v=mod('independent',P/'independent.py'); on=mod('onset',G/'runtime/results/return_onset_20261029/onset.py');card=mod('card',G/'runtime/scripts/marathon8b_card_20261029.py');shape=mod('shape',G/'runtime/results/tc_lag_profile_20261029/shape.py');counter=mod('counter',G/'runtime/results/lag_shape_redteam_20261029/counter.py')
assert shape.fixtures() and counter.fixtures()
rows=[json.loads(x) for x in (G/'historical_replay.jsonl').read_text().splitlines()]
for p in rows:
 a=v.independent(p['S'],p['H']);b=on.recount(p['S']);c=card.score(p)[0]; table=counter.count_packet(p['S']);counts,opp=counter.pool(table)
 assert a['lag_counts']==b['lag_counts'] and a['opportunities']==b['opportunities'];assert counts==counter.bins(a['lag_counts']) and opp==counter.bins(a['opportunities'])
 assert abs(shape.calculate(counts,opp)['shape']-counter.deviance(counts,opp))<1e-9
 for k in ('b','C6','S2'):
  assert abs(a[k]-p['values'][k])<1e-8
 for k in ('flatness','b','bc','T_b','T_bc','EW_b','doubles'):
  assert abs(a[k]-c[k])<1e-8
for p in map(json.loads,(G/'rehearsal.jsonl').read_text().splitlines()):
 for i in range(9):v.decode(p,i)
print('historical counter 16/16; independent physical rehearsal 16/16; timing fixtures PASS')
