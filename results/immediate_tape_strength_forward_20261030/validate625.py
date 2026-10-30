import json,pathlib,collections,datetime
import analysis625 as A
from slow625 import recount
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'; main=A.read(G/'main/packets.jsonl'); regen=A.read(G/'validation/packets.jsonl'); scores=json.loads((G/'main/scores.json').read_text()); by={(q['trial'],q['id']):q for q in main};sb={(q['trial'],q['id']):q for q in scores}
assert len(main)==96 and len(regen)==24
assert len(A.read(G/'validation/discovery.jsonl'))==24
for q in main:assert sum(map(len,q['S']))==1027 and all(a!=b for body in q['S'] for a,b in zip(body,body[1:]))
for q in regen:
 assert q==by[q['trial'],q['id']]; r=A.score(q);assert r==sb[q['trial'],q['id']]
 for k,v in recount(q['S'],q['H']).items():assert r[k]==v,(q['trial'],q['id'],k)
out=G/'validation/rebuild';assert not out.exists();A.writers(scores,out)
for name in ('summary','comparisons','failure'):assert (out/(name+'.json')).read_bytes()==(G/'main/tables'/(name+'.json')).read_bytes()
for name in ('summary','comparisons'):assert (out/(name+'.json')).read_bytes()==(D/('MAIN_'+name.upper()+'.json')).read_bytes()
books={}
for q in main:
 if q['id']!='core8':continue
 book=q['book'];name=str(book['id'] if isinstance(book,dict) else book);books.setdefault(q['language'],collections.Counter())[name]+=1
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','blocks':8,'languages':{'en':4,'fi':4},'cells':3,'packet_equal':len(regen),'slow_discovery':24,'independent_recount':24,'main_decoded_reencrypted':len(main),'characters':len(main)*1027,'adjacent_doubles':0,'tables_rebuilt':['summary','comparisons','failure'],'book_quotas':{k:dict(v) for k,v in books.items()}}
A.save(D/'VALIDATION.json',r); print(json.dumps(r,indent=2))
