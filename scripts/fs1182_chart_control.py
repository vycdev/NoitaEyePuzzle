"""Compare every public body-chart cell with the authoritative1181dependency."""
from fs1182_common import *
ns=dict(globals());defs(ROOT/'scripts/m97_1149_models.py',{'chart'},ns)
rows=[]
for b in range(9):
 old=list(ns['chart'](b));new=chart(b);assert old==new
 rows.append(dict(body=b,coordinates=83,all_equal=True))
write(R/'CHART_CONTROL1182.json',dict(status='PASS',rows=rows,coordinates=747,source=pin(ROOT/'scripts/m97_1149_models.py'),scope='Public chart functions only; no Eye or historical-answer input. Runs before Stage3 and FREEZE1182.'))
