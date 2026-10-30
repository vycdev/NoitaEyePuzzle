import collections,hashlib,json,time
from pathlib import Path
from instrument712 import L,dense,sparse,score,rank
from physical712 import verify
D=Path(__file__).resolve().parent; P=Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030'); G=P/'generated';t=time.monotonic()
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def js_hash(v):return hashlib.sha256(json.dumps(v,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
manifest=json.loads((P/'GENERATED_MANIFEST.json').read_text());wanted=['generated/main/jobs.json','generated/main/packets.jsonl','generated/main/rows.jsonl','generated/public/']
pins=[]
for rec in manifest['files']:
 path=rec['path'];rel=path.split('results/r63_held_out_card_20261030/',1)[-1]
 if any(rel==w or (w.endswith('/') and rel.startswith(w)) for w in wanted):
  f=P/rel; actual=sha(f);assert actual==rec['sha256'],str(f);pins.append({'path':str(f),'sha256':actual,'bytes':f.stat().st_size})
assert len(pins)==12,len(pins)
selected=[]; counts=collections.Counter();books=set();block={};last=None
with (G/'main/packets.jsonl').open() as f:
 for line in f:
  q=json.loads(line);trial=q['trial']
  if last is not None and trial!=last:
   if set(block)=={'R_6_3','R_6_3_NULL','K0'}:
    lang=block['K0']['language'];book=block['K0']['book']['id']
    if counts[lang]<8 and (book not in books or len(books)==9):selected.append(block);counts[lang]+=1;books.add(book)
    if len(selected)==16:break
   block={}
  last=trial
  if q['id'] in ('R_6_3','R_6_3_NULL','K0'):block[q['id']]=q
assert len(selected)==16 and counts=={'en':8,'fi':8} and len(books)==9,(counts,books)
result=[]
for b in selected:
 a,n,k=(b[x] for x in ('R_6_3','R_6_3_NULL','K0'))
 assert a['source_hash']==k['source_hash']==n['source_hash']==js_hash(a['pt'])==js_hash(k['pt'])
 assert a['book']==k['book']==n['book'] and n['parent_id']=='R_6_3'
 for q in (a,n,k):
  assert list(map(len,q['S']))==L
  for p in range(2,13):
   x=dense(q['S'],p); y=sparse(q['S'],p);assert x==y and score(x)==score(y)
  result.append({'id':q['id'],'trial':q['trial'],'language':q['language'],'book':q['book']['id'],'T':max(score(dense(q['S'],p))[1] for p in range(2,13)),'Z':[score(dense(q['S'],p))[1] for p in range(2,13)]})
 for q in (a,k):verify(q)
 perm=n['null_receipt']['P'];assert sorted(perm)==list(range(83))
 for i,(x,y) in enumerate(zip(n['S'],a['S'])):
  assert collections.Counter(x)==collections.Counter(y)
  end=max((sum(1 for _ in __import__('itertools').takewhile(lambda z:z[0]==z[1],zip(y,z))) for j,z in enumerate(a['S']) if i!=j),default=0)
  assert x[:end+1]==y[:end+1] and all(x[j]!=x[j-1] for j in range(1,len(x)))
 for h in a['H']:
  for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert all(n['S'][body][pos]==perm[a['S'][body][pos]] for pos in range(start,start+h['length']))
# Exercise same rank arithmetic, including ties and undefined cases.
assert rank(2,[1,2,2,3])==.8 and rank(None,[1]) is None and rank(1,[]) is None
elapsed=time.monotonic()-t
v={'status':'PARTIAL_PILOT','authentication':'PASS','pinned_files':pins,'blocks':16,'groups':48,'language_counts':dict(counts),'books':sorted(books),'two_routes':'PASS','physical_originals':32,'null_checks':16,'seconds':elapsed,'groups_values':result,'remaining_pilot_requirements':['actual job and row identity alignment','full-path report and frozen-target consumer rehearsal','faulty-consumer controls','independent report reconstruction','seed regeneration and measured full-path runtime']}
(D/'PILOT.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps({k:v[k] for k in ('status','blocks','groups','books','seconds')}))
