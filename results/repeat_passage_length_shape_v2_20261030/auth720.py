#!/usr/bin/env python3
import collections, hashlib, json, pathlib, time
D=pathlib.Path(__file__).resolve().parent
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
ROOT=pathlib.Path(__file__).resolve().parents[2]
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(4*1024*1024),b''): h.update(chunk)
 return h.hexdigest()
start=time.monotonic()
manifest=json.loads((ROOT/'results/repeat_map_delay_tension_20261030/GENERATED_MANIFEST.json').read_text())
refs={x['path']:x for x in manifest['files']}
checked=[]
for name in ('jobs.json','packets.jsonl','rows.jsonl'):
 rel='results/repeat_map_delay_tension_20261030/generated/main/'+name;p=SRC/'generated/main'/name; ref=refs[rel]
 sha=digest(p); assert (p.stat().st_size,sha)==(ref['bytes'],ref['sha256']);checked.append({'name':name,'bytes':ref['bytes'],'sha256':sha})
a=json.loads((ROOT/'results/repeat_map_delay_tension_20261030/TARGET_RECOUNT.json').read_text())['passage_lengths']
b={'25':3,'26':1,'27':1,'28':8,'30':1,'33':3,'34':1}
assert a==b and sum(b.values())==18 and sum(v for k,v in b.items() if int(k)<=28)==13 and max(b.values())==8
jobs=json.loads((SRC/'generated/main/jobs.json').read_text()); job={(x['trial'],x['id']):x for x in jobs};assert len(job)==len(jobs)==45056
counts=collections.Counter();blocks=collections.defaultdict(dict);n=0
with (SRC/'generated/main/packets.jsonl').open() as ps,(SRC/'generated/main/rows.jsonl').open() as rs:
 for pl,rl in zip(ps,rs,strict=True):
  p=json.loads(pl);r=json.loads(rl);k=p['trial'],p['id'];j=job.pop(k)
  assert all(p[x]==r[x]==j[x] for x in ('id','trial')) and all(p[x]==j[x] for x in ('stage','null'))
  assert p['language']==r['language']==p['book']['language'] and p['book']==r['book']
  assert p['id'] not in blocks[p['trial']];blocks[p['trial']][p['id']]=(p['source_hash'],p['language'],p['book']['id']);counts[p['id']]+=1;n+=1
assert not job and n==45056
arms=['K0','R_6_3','R_8_0','R_6_2','R_4_3'];assert counts==dict(zip(arms,[16384,16384,4096,4096,4096]))
for block in blocks.values():
 assert set(block) in (set(arms),set(arms[:2])) and len(set(block.values()))==1
out={'status':'PASS','source':'committed 661 manifest and TARGET_RECOUNT; independent transcription from published 684 note','files':checked,'counts':counts,'source_trial_blocks':len(blocks),'same_source_book_language_each_block':True,'histogram':b,'P':18,'Q':13,'B':8,'seconds':time.monotonic()-start}
(D/'AUTHENTICATION.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
