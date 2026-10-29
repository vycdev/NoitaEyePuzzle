import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
import json, pathlib, hashlib, collections, datetime
from scipy.special import betaincinv
import census263 as C
P=C.P;G=C.G

def physical(q):
 k=q['key']; n=len(k['deck']); inv=[]
 for act in k['actions']:
  assert sorted(act)==list(range(n));p=[0]*n
  for dest,origin in enumerate(act):p[origin]=dest
  inv.append(p)
 def run(seq,decode):
  pos=[0]*n
  for i,label in enumerate(k['deck']):pos[label]=i
  hist=[];last=None;out=[]
  for value in seq:
   sites=k['read'][:]
   if k.get('id')=='TS4':
    for a in hist:sites=[k['fast'][a][p] for p in sites]
   assert len(set(sites))==len(sites)
   if last is not None and pos[last] in sites:
    assert k.get('id')=='TS4';new=next(t for t in range(n) if t not in sites);other=pos.index(new);pos[last],pos[other]=new,pos[last]
   if decode:
    label=value;a=sites.index(pos[label]);out.append(a)
   else:
    a=value;label=pos.index(sites[a]);out.append(label)
   pos=[inv[a][p] for p in pos];hist=(hist+[a])[-4:];last=label
  return out
 for plain,cipher in zip(q['pt'],q['S']):assert run(cipher,True)==plain and run(plain,False)==cipher
 return sum(map(len,q['S']))

def compare(new,old):
 assert len(new)==len(old) and set(new)==set(old)
 bad=[]
 for uid in sorted(new):
  a,b=new[uid],old[uid]
  if any(a[x]!=b[y] for x,y in [('lag_counts','lag_counts'),('lag_opportunities','opportunities'),('counts','counts'),('opportunities','bin_opportunities')]):bad.append(uid)
 return bad

def main():
 C.clock('before physical and historical audit');seal=json.loads((P/'CLOSED_SEAL.json').read_text());assert C.sha(G/'ROWS.jsonl')==seal['rows'] and C.sha(P/'TABLES.json')==seal['tables'];rows={r['uid']:r for r in map(json.loads,(G/'ROWS.jsonl').open())};allrows=C.load(); selected=[]
 for k in sorted(set(x[1] for x in allrows)):
  rr=[x for x in allrows if x[1]==k]
  if k.startswith('234|'):selected+=rr[:8]
  else:
   for l in ['en','fi']:selected.append(next(x for x in rr if x[2]['language']==l))
 physicals=[dict(uid=x[0],characters=physical(x[2])) for x in selected]
 # Pin the closed historical files, then compare every lag and bin count and opportunity.
 p1=C.ROOT/'generated/RESCORED.jsonl';p2=C.V/'generated/main_v2_scores.jsonl';manifest=json.loads((C.ROOT/'GENERATED_MANIFEST.json').read_text());m=next(x for x in manifest['files'] if x['path'].endswith('/generated/RESCORED.jsonl'));assert C.sha(p1)==dict(bytes=m['bytes'],sha256=m['sha256']);vs=json.loads((C.V/'CLOSED_OUTPUT_SEAL_V2.json').read_text());m2=next(x for x in vs['files'] if x['path'].endswith('main_v2_scores.jsonl'));assert C.sha(p2)==dict(bytes=m2['bytes'],sha256=m2['sha256'])
 # The comparator fixture exercises the actual function and identity coverage.
 a={'x':dict(lag_counts=[0],lag_opportunities=[1],counts=[0],opportunities=[1])};b={'x':dict(lag_counts=[0],opportunities=[1],counts=[0],bin_opportunities=[1])};assert compare(a,b)==[];bad=json.loads(json.dumps(b));bad['x']['lag_counts']=[1];assert compare(a,bad)==['x']
 for v in [{},dict(b,y=b['x'])]:
  try:compare(a,v)
  except AssertionError:pass
  else:raise AssertionError('identity comparator failed')
 old1={r['uid']:r for r in map(json.loads,p1.open())};old2={}
 for r in map(json.loads,p2.open()):
  if r['id']=='TB3':
   uid='234|main_v2|TB3|none|'+str(r['trial']);assert uid not in old2;old2[uid]=r
 x1={k:v for k,v in rows.items() if not k.startswith('234|')};x2={k:v for k,v in rows.items() if k.startswith('234|')};diff=compare(x1,old1)+compare(x2,old2)
 # Separate interval implementation and clean aggregate rebuild.
 agg=[]
 for name in sorted({r['cohort'] for r in rows.values()}):
  for lang in ['all','en','fi']:
   sub=[r for r in rows.values() if r['cohort']==name and (lang=='all' or r['language']==lang)];valid=[r for r in sub if r['hump'] is not None];n=len(valid);h=sum(bool(r['hump']) for r in valid);lo=float(betaincinv(h,n-h+1,.025)) if h else 0.;hi=float(betaincinv(h+1,n-h,.975)) if h<n else 1.;agg.append(dict(cohort=name,language=lang,n=len(sub),valid=n,missing=len(sub)-n,humped=h,interval95=[lo,hi]))
 orig=json.loads((P/'TABLES.json').read_text());assert len(orig)==len(agg)
 maxerr=0.
 for a,b in zip(orig,agg):
  for k in ['cohort','language','n','valid','missing','humped']:assert a[k]==b[k]
  maxerr=max(maxerr,max(abs(x-y) for x,y in zip(a['interval95'],b['interval95'])))
 assert maxerr<1e-12
 dest=G/'clean';dest.mkdir(exist_ok=True);C.dump(dest/'TABLES.json',agg)
 C.dump(P/'AUDIT.json',dict(physical=physicals,physical_count=len(physicals),historical_files={str(p1):C.sha(p1),str(p2):C.sha(p2)},historical_compared=[len(old1),len(old2)],historical_differences=diff,independent_interval_max_error=maxerr,clean_tables=C.sha(dest/'TABLES.json'),comparator_fixture=True,comparator_rehearsed_after_freeze=True))
 C.clock('physical and historical checkpoint',differences=len(diff));assert not diff
if __name__=='__main__':main()
