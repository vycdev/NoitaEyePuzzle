"""Rebuild saved report and independently derive sharp missing-null bounds."""
import json,pathlib
from report646 import write
P=pathlib.Path(__file__).resolve().parent;G=P/'generated'
rows=json.loads((G/'ROWS.json').read_text());expected=json.loads((G/'MAIN_REPORT.json').read_text());actual=write(rows,G,'closeout_rebuilt');assert actual==expected
by={(r['trial'],r['id']):r for r in rows};trials=sorted({r['trial'] for r in rows});delta=0;lower=upper=0;missing=[]
for t in trials:
 o=by[t,'DICE24']['C5'];n=by[t,'DICE24_NULL']
 if n.get('FAIL'):
  missing.append({'trial':t,'original_C5':o}); lower+=int(o)-1;upper+=int(o)
 else:
  d=int(o)-int(n['C5']);delta+=d;lower+=d;upper+=d
assert lower==26 and upper==27 and len(trials)==256
out={'status':'INCOMPLETE_NULL','sharp_C5_difference_bounds':[lower/len(trials),upper/len(trials)],'missing':missing,'complete_net_discordances':delta,'report_rebuilt_equal':True,'report_issues':['Original writer gives wider valid bounds [-1,+1] per missing null rather than sharp bounds using the known original C5.','Original writer attaches a subgroup verdict and p to the complete Finnish stratum. The predeclared primary is pooled; no language subgroup is a primary verdict.','The original writer and its exact rebuild remain preserved; these annotations do not change any result or permit a formal primary verdict.']}
(P/'CLOSEOUT_QC.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
