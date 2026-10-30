import json,pathlib,collections,datetime
import analysis597 as A
from slow597 import recount
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';main=A.read(G/'main/packets.jsonl');other=A.read(G/'validation/packets.jsonl');scores=json.loads((G/'main/scores.json').read_text());by={(q['trial'],q['id']):q for q in main};sb={(q['trial'],q['id']):q for q in scores};checks=0
assert len(main)==320 and len(other)==40
for q in main:
 assert sum(map(len,q['S']))==1027 and all(a!=b for body in q['S'] for a,b in zip(body,body[1:]))
for q in other:
 old=by[q['trial'],q['id']];assert q==old,(q['trial'],q['id'],'packet')
 fast=A.score(q);assert fast==sb[q['trial'],q['id']]
 slow=recount(q['S'],q['H'])
 for k,v in slow.items():assert fast[k]==v,(q['trial'],q['id'],k,fast[k],v)
 checks+=1
# Rebuild full summary and comparisons in a newly created empty directory.
out=G/'validation/rebuild';assert not out.exists();A.writers(scores,out)
for name in ('summary.json','comparisons.json','failure.json'):
 assert (out/name).read_bytes()==(G/'main/tables'/name).read_bytes(),name
for name in ('summary','comparisons'):
 assert (out/(name+'.json')).read_bytes()==(D/('MAIN_'+name.upper()+'.json')).read_bytes()
books={};rejects=[]
for q in main:
 if q['id']!='K0':continue
 book=q['book'];name=str(book['id'] if isinstance(book,dict) else book)
 books.setdefault(q['language'],collections.Counter())[name]+=1
 rejects.append({'trial':q['trial'],'source':q['source_rejections'],'source_attempts':q['source_attempts'],'key_attempts':q['key_attempts'],'core_attempts':q['core_attempts']})
for v in books.values():assert max(v.values())-min(v.values())<=1
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','blocks':8,'languages':{'en':4,'fi':4},'cells':5,'packet_exact':checks,'independent_slow_counts':checks,'main_roundtrips':len(main),'main_characters':len(main)*1027,'doubles':0,'tables_rebuilt':['summary','comparisons','failure'],'book_quotas':{k:dict(v) for k,v in books.items()},'source_and_key_rejections':rejects}
A.save(D/'VALIDATION.json',result);print(json.dumps({k:v for k,v in result.items() if k!='source_and_key_rejections'},indent=2))
