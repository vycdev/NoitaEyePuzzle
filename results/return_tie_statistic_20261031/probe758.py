import sys,pathlib,os,json,collections,hashlib
R=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(R/'results/marathon38_20261031'))
import common756 as C
os.environ.update(EDIT_NAMESPACE='758000000',TMPDIR=str(R/'results/return_tie_statistic_20261031/generated/tmp'),XDG_CACHE_HOME=str(R/'results/return_tie_statistic_20261031/generated/cache'))
for name in ['results/eye_return_ties_20261030/generated/main','results/eye_return_ties_20261030/generated/screen','results/map_corner_confirm_20261031/generated/main','results/map_corner_confirm_20261031/generated/placement','results/marathon38_20261031/generated/menu','results/repeat_map_delay_tension_20261030/generated/main']:
 c=collections.Counter();first={}
 for p in C.stream(R/name/'packets.jsonl'):
  c[p['id']]+=1
  if p['id'] not in first:first[p['id']]={k:p.get(k) for k in ['trial','id','machine','placement','w','kind','language','control','strict_R0']}
 print(json.dumps(dict(path=name,counts=c,first=first)),flush=True)
print('books',[(b['book'],b['language'])for b in C.S.S.books()])
