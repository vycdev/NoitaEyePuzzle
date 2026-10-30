import os,json,hashlib,time,datetime,collections,pathlib,subprocess
D=pathlib.Path(__file__).resolve().parent
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
R='results/repeat_map_delay_tension_20261030/'
start=time.monotonic()
def pin(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def load(p):return json.loads(p.read_text())
def lines(p):
 with p.open() as f:
  for s in f:yield json.loads(s)
manifest=load(B/(R+'GENERATED_MANIFEST.json'))
paths=[R+'generated/main/'+x for x in ('jobs.json','packets.jsonl','rows.jsonl')]+[e['path'] for e in manifest['files'] if '/generated/public/' in e['path']]
expected={e['path']:e for e in manifest['files']}; pins=[]
for path in paths:
 p=B/path;x=pin(p);e=expected[path];assert x['sha256']==e['sha256'] and x['bytes']==e['bytes'],path;pins.append(x)
for name in ('PROTOCOL_661.json','TARGET_RECOUNT.json','SUMMARY_ALL.json','GENERATED_MANIFEST.json','ALLOCATION.json','AUTHENTICATION.json','PRE_FRESH_SEAL.json'):
 p=B/R/name;x=pin(p); blob=subprocess.check_output(['git','show','99caea60:'+R+name]);assert hashlib.sha256(blob).hexdigest()==x['sha256'],name;pins.append(x)
for name,commit in [('notes/REPEAT_MAP_DELAY_TENSION_20261030.md','99caea60'),('notes/R63_HELD_OUT_CARD_20261030.md','5e91fa8c')]:
 p=B/name;x=pin(p);assert hashlib.sha256(subprocess.check_output(['git','show',commit+':'+name])).hexdigest()==x['sha256'];pins.append(x)
seal=load(B/(R+'PRE_FRESH_SEAL.json')); checked=[]
for entry in seal['files']:
 p=B/entry['path'];z=pin(p);assert z['sha256']==entry['sha256'] and z['bytes']==entry['bytes'];checked.append(z)
jobs=load(B/(R+'generated/main/jobs.json')); j={(q['trial'],q['id']) for q in jobs};assert len(j)==len(jobs)==45056
counts=collections.Counter(q['id'] for q in jobs);assert counts=={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096}
bytrial={};seen=set();lang=collections.Counter();books=collections.Counter();lengths=collections.Counter();arms={}
for p in lines(B/(R+'generated/main/packets.jsonl')):
 k=p['trial'],p['id'];assert k in j and k not in seen;seen.add(k)
 core=(p['source_hash'],json.dumps(p['book'],sort_keys=True),p['language']);old=bytrial.setdefault(p['trial'],core);assert old==core
 assert p['book']['language']==p['language'];lang[p['id'],p['language']]+=1;books[p['language'],p['book']['id']]+=1
 lengths[tuple(map(len,p['S']))]+=1;arms.setdefault(p['trial'],set()).add(p['id'])
assert len(seen)==len(j) and list(lengths)==[(98,102,117,101,136,123,118,119,113)]
assert all(lang[a,l]==counts[a]//2 for a in counts for l in ('en','fi'))
rows=set()
for r in lines(B/(R+'generated/main/rows.jsonl')):
 k=r['trial'],r['id'];assert k in j and k not in rows;rows.add(k)
assert rows==j
out={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'paths':pins,'sealed_closure':checked,'counts':dict(counts),'languages':{f'{a}/{l}':n for (a,l),n in lang.items()},'books':{f'{l}/{b}':n for (l,b),n in books.items()},'nine_lengths':list(next(iter(lengths))),'unique_blocks':len(bytrial),'complete_five_arm_blocks':sum(len(x)==5 for x in arms.values()),'paired_source_hash_book_language':True,'rows_jobs_packets_identity':True}
(D/'INPUTS.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('paths','sealed_closure')}))
