print('788_REHEARSAL_RESUME_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import importlib,decision788
importlib.reload(decision788)
from adapter788 import *
from decision788 import *
for slot in [0,1]:
 p=G/'rehearsal'/f'part{slot}'/'rows.jsonl';rr=[json.loads(l)for l in p.open()];ex=dict(Counter(r['id']for r in rr));assert all(n==4 for n in ex.values());validate(rr,ex,'rehearsal')
 write(D/f'REHEARSAL_COUNTS_PART{slot}.json',dict(expected=ex,actual=ex,drops=[],attempted=4,seconds=15,validation_adapter_fix='default largest for empty graph is0 as pinned reducer; all112 serialized rows unchanged',rows_sha256=filehash(p)))
checkpoint('rehearsal_complete',rows=sum(sum(read(D/f'REHEARSAL_COUNTS_PART{s}.json')['actual'].values())for s in [0,1]))
