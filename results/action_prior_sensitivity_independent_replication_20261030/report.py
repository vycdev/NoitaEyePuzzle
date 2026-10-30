import json,sys
from pathlib import Path
rows=[json.loads(x)['o'] for x in Path(sys.argv[1]).read_text().splitlines()];t=json.loads(Path(sys.argv[2]).read_text());n=len(rows)//21;lines=[f'# Serialized report: {n} replicates', '', 'Each row has WRONG8 and CORE8 paired; changes are CORE8 minus WRONG8.', '', '| Cell/reader/event | WRONG8, CORE8 | change | bootstrap 95% |', '|---|---:|---:|---|']
for name,v in t['events'].items():
 c=[v['EN']['counts'][i]+v['FI']['counts'][i] for i in range(2)];lines.append(f"| {name} | {c[0]}, {c[1]} | {v['change']:.8f} | {v['bootstrap95']} |")
for lang in [0,1]:
 first=[r for r in rows if r['lang']==lang and r['cell']=='k0' and r['reader']=='K0'];lines+=['',f"{'EN' if lang==0 else 'FI'} unsafe WRONG8 actions: {sum(r['unsafe'] for r in first)}; rejected WRONG8/CORE8 recipes: {[sum(r['rejects'][j] for r in first) for j in range(2)]}."]
lines+=['','Full language-specific intervals, paired tables, guards, inequality-run bins and censor/opportunity counts are in the accompanying JSON table.'];Path(sys.argv[3]).write_text('\n'.join(lines)+'\n')
