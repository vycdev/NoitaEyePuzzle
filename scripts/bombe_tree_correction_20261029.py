"""Preserve and deterministically repair two mutation-fork collisions; no case resampling."""
import sys
sys.dont_write_bytecode=True
from affine_bombe_20261029 import *
import shutil
clock('stage4 before mutation-tree correction')
audit=read(OUT/'B_INDEPENDENT_INPUT_AUDIT.json');bad=audit['bad_opening_relationships'];assert len(bad)==2 and all(b['suite']=='benchmark' and b['kind']=='mutated' for b in bad)
old=GEN/'tree_v1';old.mkdir(exist_ok=True)
files=sorted(GEN.glob('benchmark_*.in'))+sorted(GEN.glob('benchmark_*.cases.json'))
pins=[pin(p) for p in files];put(old/'ALL_INPUT_PINS.json',pins);plantpin=pin(GEN/'benchmark_plants.json');put(old/'PLANT_PIN.json',plantpin)
for b in bad:
 for suffix in ['.in','.cases.json','.six_mutated.in','.six_all.in']:
  p=GEN/(b['stem']+suffix)
  if p.exists():shutil.copy2(p,old/p.name)
for p in sorted(GEN.glob('benchmark_*.out.jsonl'))+sorted(GEN.glob('benchmark_*.six_*.jsonl')):p.rename(old/p.name)
for name in ['B_BENCHMARK_PLANTS.json','B_BENCHMARK_INPUTS.json','B_BENCHMARK_SINGLE.json','B_BENCHMARK_SIX.json','B_BENCHMARK_EQUIVALENCE.json','B_COST_AND_INFORMATION.json','B_MAIN_TABLE.csv','B_INDEPENDENT_INPUT_AUDIT.json','B_TRACE_EXAMPLE.json']:
 p=OUT/name;shutil.copy2(p,old/name)
shutil.copy2(ROOT/'notes/AFFINE_CERTIFICATES_AND_BOMBE_20261029.md',old/'PRE_CORRECTION_REPORT.md')
p=ROOT/'scripts/bombe_data_20261029.py';source_before=pin(p);s=p.read_text()
needle="v=rng.choice([a for a in range(A) if a not in banned])\n   for j in js:result[j][t]=v"
replacement="""v=rng.choice([a for a in range(A) if a not in banned])
   # Keep the same RNG draw/stream, repairing only a collision with an already-mutated sibling.
   current={result[j][t] for j in range(9) if j not in js and t<len(result[j]) and tuple(true[j][:t])==h[:-1]}
   if v in current:v=next(a for a in range(A) if a not in banned and a not in current)
   for j in js:result[j][t]=v"""
assert needle in s;s=s.replace(needle,replacement);p.write_text(s)
put(OUT/'B_TREE_CORRECTION.json',dict(clock=clock('stage4 mutation-tree correction frozen before regeneration'),issue='Two mutation guesses independently changed sibling fork characters to the same new value. Each single replacement avoided original siblings but did not check a sibling changed earlier in the same guess.',affected_cases=bad,fix='Consume exactly the original RNG choice; only if it now collides with a changed sibling, deterministically use the smallest alphabet value outside both original and current sibling values. No extra draw, case replacement, key or source change.',original_receipts_and_outputs='generated/tree_v1/',source_before=source_before,source_after=pin(p),binary_unchanged=pin(GEN/'bombe'),planned_validation='Every unaffected bank byte-identical; planted packet file byte-identical; complete physical/tree audit, single-worker trace checks and six-worker timings repeated. Preserve original measurements as historical.'))
