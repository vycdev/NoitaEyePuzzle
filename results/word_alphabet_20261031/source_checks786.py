print('786_SOURCE_CHECKS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,re
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v2context786 import *
from validate786 import source_rebuilder
from census786 import separate_source_check
clock('source_rebuild_controls_before');S=source_rebuilder();b=read(G/'books.jsonl');maps={0:{x['book']:dict(alphabet=x['alphabet'],words=re.findall(r'[^ ]+ *',x['text'])) for x in b['books']}}
for vv,bs in b['word_books'].items():maps[int(vv)]={x['book']:dict(alphabet=x['alphabet'],words=list(x['text']),token_scale=x['token_scale']) for x in bs}
seen=set();checks=[]
for o in rows(G/'source_census.jsonl'):
 s=o['source'];key=o['cell'],s['book']
 if key in seen:continue
 assert separate_source_check(s);v=s.get('V') or 0;S.SOURCE_NS=786000000 if v else 781000000;S.books=lambda v=v:maps[v];pt,plan=S.rebuild(s);assert pt==s['pt'],key;assert plan is None or canon(plan)==canon(s['plan']),key;seen.add(key);checks.append(dict(cell=o['cell'],book=s['book'],source_hash=digest(s),independent_suffix=True))
 if len(seen)==54:break
assert len(seen)==54
save('SOURCE_REBUILD_CONTROLS.json',dict(passed=True,checks=checks,clock=clock('source_rebuild_controls_after')))
