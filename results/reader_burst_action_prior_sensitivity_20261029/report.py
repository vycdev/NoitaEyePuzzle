#!/usr/bin/env python3
import json,sys,pathlib
source,dest=sys.argv[1:]
a=json.loads(pathlib.Path(source).read_text());rows=a['table']; lines=[f"# Paired reader-burst sensitivity: {a['n']} groups",'',f"{a['pairs']} prior-pairs; {a['draws']} language-stratified whole-group bootstrap draws. Pointwise intervals are not simultaneous. Exact per-language event intervals and conservative balanced marginal bounds are in TABLES.json. Spectrum counts and censor/opportunity values are in CASE_TABLE.csv and TABLES.json.",'','| Reader | Cell | Event | WRONG8 | CORE8 | Change | Pointwise bootstrap 95% | Paired 2x2 |','| --- | --- | --- | ---: | ---: | ---: | --- | --- |']
for r in rows:
 if r['metric'] in ('mask','any13','return13'):
  lo,hi=r['pointwise_bootstrap95'];lines.append(f"| {r['reader']} | {r['cell']} | {r['metric']} | {r['wrong_balanced_rate']:.6f} | {r['core_balanced_rate']:.6f} | {r['change']:+.6f} | [{lo:+.6f}, {hi:+.6f}] | {r['event_2x2_wrong_by_core']} |")
lines+=['','Rates and changes are descriptive under the two stated action priors and two source books. Whole-replicate bootstrap intervals for rare events can collapse at zero; the per-language exact bounds must be retained and do not prove equality. Complete inequality-burst counts are per pair and can exceed one.','']
pathlib.Path(dest).write_text('\n'.join(lines))
