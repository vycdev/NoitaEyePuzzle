"""Deterministic numerical prose from a sealed replay-grade receipt."""
import json,sys
from pathlib import Path
from pipeline457 import sha
p=Path(sys.argv[1]);g=json.loads((p/'replay_grade.json').read_text());assert sha(g)==json.loads((p/'replay_grade.seal.json').read_text())['sha256']
lines=[f"Ten-case gain mean: {'undefined' if g['ten_case_mean'] is None else format(g['ten_case_mean'],'.12g')}; positive gains: {g['positive_count']}/10.",f"Nine finite gains average {g['finite_mean']:.12f} bits; seven fresh finite gains average {g['fresh_finite_mean']:.12f} bits."]
for r in g['cases']:
 gain='undefined' if r['gain'] is None else f"{r['gain']:+.9f}"
 lines.append(f"{r['tag']}: truth {'present' if r['truth_present'] else 'absent'}; A rank {r['A_rank']}, B2 rank {r['B2_rank']}, gain {gain}.")
(p/'numerical_prose.txt').write_text('\n'.join(lines)+'\n')
