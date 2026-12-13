from common import eyes, TMP, pooled
import json
from time import perf_counter
t=perf_counter()
rows,_=eyes()
assert sum(map(len,rows))==1018
draws=list(pooled(rows,'pool',999))
(TMP/'draws.json').write_text(json.dumps(draws))
print('attempts',sum(a for a,r in draws),'seconds',perf_counter()-t)
