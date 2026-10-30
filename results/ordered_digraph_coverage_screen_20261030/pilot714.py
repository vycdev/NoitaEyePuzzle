#!/Users/vycdev/eyeloop/venv/bin/python
"""Small synthetic block pilot. Does not authorize the main census."""
import json,time,collections,importlib.util,sys,pathlib
from instrument714 import dense,literal
P=pathlib.Path(__file__).resolve().parent
A=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030')
B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/dice_parity_lock_20261030')
def module(path):
 spec=importlib.util.spec_from_file_location('phys_'+path.stem,path); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
pa=module(A/'reused611/second599.py'); pb=module(B/'physical646.py')
def choose(candidates):
 picked=[]
 for lang in ('en','fi'):
  pool=[q for q in candidates if q['language']==lang]; used=set(); selected=[]
  for q in pool:
   book=q['book']['id']
   if book not in used: selected.append(q);used.add(book)
   if len(selected)==8:break
  for q in pool:
   if len(selected)==8:break
   if q not in selected:selected.append(q)
  assert len(selected)==8
  picked.extend(selected)
 return {q['trial'] for q in picked}
def third(S):
 edges=[]
 for b in S:
  for i in range(1,len(b)):edges.append((b[i-1],b[i]))
 repeated=0; C=0
 for e in set(edges):
  n=edges.count(e);C+=n*(n-1)//2;repeated+=n>=2
 return len(edges),len(set(edges)),C,repeated
def null_check(parent,q):
 perm=q['null_receipt']['P']; assert sorted(perm)==list(range(83))
 for i,(a,b) in enumerate(zip(parent['S'],q['S'])):
  assert collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
  cuts=[]
  for j,other in enumerate(parent['S']):
   if i==j:continue
   k=0
   while k<min(len(a),len(other)) and a[k]==other[k]:k+=1
   cuts.append(k)
  assert a[:max(cuts)+1]==b[:max(cuts)+1]
 for h in parent['H']:
  for bi,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   for t in range(start,start+h['length']):assert q['S'][bi][t]==perm[parent['S'][bi][t]]
def scan(base,path,anchor,roles,which):
 t=time.monotonic(); candidates=[]
 with path.open() as f:
  for line in f:
   q=json.loads(line)
   if q['id']==anchor:candidates.append({k:q[k] for k in ('trial','language','book')})
 ids=choose(candidates); packets={}
 with path.open() as f:
  for line in f:
   q=json.loads(line)
   if q['trial'] in ids and q['id'] in roles:
    key=(q['trial'],q['id']);assert key not in packets;packets[key]=q
 assert len(packets)==48
 sums=[]; physical=0;nulls=0;books={}; timings=collections.Counter()
 for trial in sorted(ids):
  group=[packets[(trial,r)] for r in roles]; assert len({q['source_hash'] for q in group})==1 and len({json.dumps(q['book'],sort_keys=True) for q in group})==1
  books[str(trial)]=group[0]['book'];p=group[0]
  for q in group:
   assert len(q['S'])==9 and [len(s) for s in q['S']]==[98,102,117,101,136,123,118,119,113]
   tick=time.monotonic(); x=dense(q['S']);assert x==literal(q['S']);timings['two_counters']+=time.monotonic()-tick
   tick=time.monotonic(); assert third(q['S'])==(x['T'],x['D'],x['C'],x['repeated']);timings['third']+=time.monotonic()-tick
   tick=time.monotonic()
   if q['id'].endswith('_NULL'):
    assert q['parent_id']==anchor
    if which=='644':null_check(p,q)
    else:pb.verify_null(p,q)
    nulls+=1
   else:
    if which=='644':pa.verify(q)
    else:pb.verify_original(q)
    physical+=1
   timings['physical_or_null']+=time.monotonic()-tick
   sums.append({'trial':trial,'id':q['id'],'language':q['language'],'book':q['book']['id'],'D':x['D'],'C':x['C']})
 return {'blocks':sorted(ids),'books':books,'groups':len(sums),'physical_originals':physical,'nulls':nulls,'seconds':time.monotonic()-t,'timings':dict(timings),'rows':sums}
if __name__=='__main__':
 out={};out['644']=scan(A,A/'generated/main/packets.jsonl','R_6_3',['R_6_3','R_6_3_NULL','K0'],'644');out['662']=scan(B,B/'generated/main.jsonl','DP24',['DP24','DP24_NULL','K0'],'662');out['status']='PARTIAL_PILOT';out['not_done']=['seed regeneration','own-corner independent discovery','2000-draw summaries','consumer and rendering fault tests','release forecast'];print(json.dumps(out,sort_keys=True,indent=2))
