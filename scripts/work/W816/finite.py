"""Save the complete six-residue truth-table comparisons."""
from pathlib import Path
import subprocess
import json
root=Path(__file__).resolve().parents[3]
rows={}
for name in ('finite','square'):
    for line in subprocess.check_output([root/'generated/work_W816'/name],text=True).splitlines():
        print(line)
        test,a,b,c,d,e,t=line.split()
        record=dict(yes=int(a),empty=int(b),nonlocal_rejections=int(c),solves=int(d),cpu=float(t))
        record['orbit_proofs' if test=='square' else 'branched']=int(e)
        rows[test]=record
assert sum(q['yes']+q['empty']+q['nonlocal_rejections'] for q in rows.values())==23068672
(root/'results/work/W816/finite.json').write_text(json.dumps(rows,sort_keys=True)+'\n')
