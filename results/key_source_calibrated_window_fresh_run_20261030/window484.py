import csv, hashlib, json, statistics
from pathlib import Path
p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_cohort_transfer_calibration_20261030')
o=Path(__file__).parent
names=['DESIGN.json','JOBS.json','SUMMARY.json','GROUP_VALUES.csv']
hashes={n:hashlib.sha256((p/n).read_bytes()).hexdigest() for n in names}
with (p/'GROUP_VALUES.csv').open() as f: rows=list(csv.DictReader(f))
groups={}
for r in rows: groups.setdefault(int(r['cohort']),[]).append(float(r['E8']))
assert len(groups)==64 and all(len(v)==8 for v in groups.values())
medians=[statistics.median(groups[i]) for i in sorted(groups)]
s=json.loads((p/'SUMMARY.json').read_text())['tables']['8']['cohorts']
assert all(a==b['E8'] for a,b in zip(medians,s))
x=sorted(medians)
z={'source_sha256':hashes,'cohorts':64,'ranks_one_based':[2,63],'window_inclusive':[x[1],x[62]],'independently_recomputed_from_group_values':True,'published_results_known_to_planners':True,'prior_executor_numeric_endpoint_knowledge':'none before WINDOW_RULE.json','coverage':'finite empirical order statistics, not guaranteed coverage'}
(o/'WINDOW_RECEIPT.json').write_text(json.dumps(z,indent=2)+'\n')
print(json.dumps(z,indent=2))
