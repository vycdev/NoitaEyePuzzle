import json,collections,hashlib,random,datetime
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated'
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
def audit(stage):
 d=G/stage;packets=[json.loads(x) for x in (d/'packets.jsonl').read_text().splitlines()];nulls=json.loads((d/'nulls.json').read_text());jobs=json.loads((d/'jobs.json').read_text());draws=json.loads((d/'draws.json').read_text())
 for p,n in zip(packets,nulls):
  S=p['S'];T=n['S'];perm=n['info']['permutation'];assert sorted(perm)==list(range(83))
  lengths=[]
  for i in range(9):
   fixed=0
   for j in range(9):
    if i==j:continue
    x=0
    while x<min(len(S[i]),len(S[j])) and S[i][x]==S[j][x]:x+=1
    if i<j:lengths.append(x)
    fixed=max(fixed,x+1)
   assert S[i][:fixed]==T[i][:fixed] and collections.Counter(S[i])==collections.Counter(T[i]) and all(a!=b for a,b in zip(T[i],T[i][1:]))
  assert tuple(lengths)==PREFIX
  for h in p['H']:
   for body,start,end in ((h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])):
    assert all(T[body][t]==perm[S[body][t]] for t in range(start,end))
 en=[x['trial'] for x in jobs if x['trial']%9<3];fi=[x['trial'] for x in jobs if x['trial']%9>=3];r=random.Random(366200000)
 for draw in draws:
  expected=[en[r.randrange(len(en))] for _ in en]+[fi[r.randrange(len(fi))] for _ in fi]
  assert collections.Counter(draw)==collections.Counter(expected) and draw==expected
 return {'groups':len(packets),'null_invariants':'PASS','original_prefix_tree':'PASS','bootstrap_index_multiplicities':'PASS','draws':len(draws)}
for x in json.loads((O/'INPUT_CLOSURE.json').read_text())['files']:
 b=Path(x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],x['path']
out={'pilot':audit('pilot'),'main':audit('main'),'source_pins_after':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(O/'INDEPENDENT_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
