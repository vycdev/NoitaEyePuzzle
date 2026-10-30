#!/Users/vycdev/eyeloop/venv/bin/python
"""Supplementary validation; frozen scientific functions are imported unchanged."""
import json, hashlib, shutil, sys, time
from pathlib import Path
import recount as r
R=Path(__file__).resolve().parent; G=R/'generated'
def dump(p,x): r.dump(p,x)
def digest(p): return r.sha(p)
def compare(own,producer):
 a={(x['trial'],x['id']):x for x in own}; b={}
 for x in producer:
  key=(x['trial'],x['id'])
  if key in a:
   assert key not in b; b[key]=x
 assert a.keys()==b.keys()
 for k,x in a.items():
  y=b[k]; c=y['counts']; assert y['language']==x['language']; assert c['lag_counts']==x['hits']; assert c['S2']==x['S2']; assert c['E8']==x['E8']; assert r.event(c['S2'],sum(c['lag_counts'][:8]))=={z:x[z] for z in ('band','low','joint')}
 return {'records':len(a),'lag_cells':64*len(a),'fields':['language','lag_counts','S2','E8','derived event']}
def report(rows,compar):
 s=r.summary(rows); b=r.bounds(rows); return json.dumps({'scientific_prose':r.prose(rows),'quadrants':s,'bounds':b,'comparison':compar},sort_keys=True,indent=2)+'\n'
def generate(folder,packets,producer,force_counts=None):
 folder.mkdir(parents=True,exist_ok=False)
 p=folder/'export.jsonl';p.write_text(''.join(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n' for x in packets))
 loaded=[json.loads(x) for x in p.read_text().splitlines()];r.validate(loaded,sorted(set(x['trial'] for x in loaded))); rows=[r.score(x) for x in loaded]
 if force_counts:
  for x in rows:
   s,e=force_counts(x); x.update(S2=s,early=e,E8=e/s if s else None,**r.event(s,e)); x['hits']=[0]*64;x['hits'][0]=e;x['hits'][8]=s-e
 dump(folder/'scores.json',rows)
 # Rebuild mock producer projections independently from frozen scores.
 mock=[{'trial':x['trial'],'id':x['id'],'language':x['language'],'counts':{'lag_counts':x['hits'],'S2':x['S2'],'E8':x['E8']}} for x in rows] if producer is None else producer
 dump(folder/'producer.json',mock); c=compare(rows,mock);dump(folder/'comparison.json',c)
 dump(folder/'summary.json',r.summary(rows));dump(folder/'bounds.json',r.bounds(rows));dump(folder/'bootstrap.json',r.boot(rows));(folder/'report.txt').write_text(report(rows,c));return rows,mock
def check(folder):
 rows=json.loads((folder/'scores.json').read_text());prod=json.loads((folder/'producer.json').read_text());c=compare(rows,prod)
 assert json.loads((folder/'comparison.json').read_text())==c
 assert json.loads((folder/'summary.json').read_text())==r.summary(rows)
 assert json.loads((folder/'bounds.json').read_text())==r.bounds(rows)
 assert json.loads((folder/'bootstrap.json').read_text())==r.boot(rows)
 assert (folder/'report.txt').read_text()==report(rows,c)
 # Recompute ciphertext measurements unless explicitly a labelled count-level fixture.
 if not (folder/'count_level').exists():
  packets=[json.loads(x) for x in (folder/'export.jsonl').read_text().splitlines()]; assert [r.score(x) for x in packets]==rows
 return True
def expect_bad(f):
 try:f()
 except (AssertionError,KeyError,ValueError):return
 raise AssertionError('corruption escaped')
def controls():
 start=time.monotonic();d=G/'supplementary_controls';assert not d.exists();d.mkdir()
 a=[1,2]+[10]*65;b=[1,3]+[11]*65
 for l in (1,8,9,32,33,64):b[1+l]=10
 bodies=[a,b]+[[] for _ in range(7)]
 packets=[{'trial':i,'id':'K0_NULL' if arm else 'K0','control':arm,'language':'en' if i<32 else 'fi','S':bodies} for i in range(64) for arm in (True,False)]
 # serialized actual ciphertext route
 generate(d/'actual_a',packets,None);generate(d/'actual_b',packets,None);check(d/'actual_a');check(d/'actual_b')
 assert all(p.read_bytes()==(d/'actual_b'/p.name).read_bytes() for p in (d/'actual_a').iterdir())
 # Count-level instruments are labelled and exercise all four quadrants and missingness.
 for positive in (False,True):
  def counts(x):
   i=x['trial']; return (55,12) if positive and i==0 else [(54,10),(60,20),(81,30),(0,0)][i%4]
  folder=d/('positive' if positive else 'zero'); rows,mock=generate(folder,packets,None,counts);(folder/'count_level').write_text('Artificial count-level instrument; not a source-law draw.\n');check(folder)
  assert sum(x['joint'] for x in rows if not x['control'])==int(positive)
  assert ('Original joint 1/64' if positive else 'Original joint 0/64') in (folder/'report.txt').read_text()
  assert r.summary(rows)['original_all']['missing']==16
 # Rehashed semantic corruption: recompute a manifest after changing underlying score/producer;
 # semantic verification must still fail independently of hashes.
 folder=d/'actual_a'; original=(folder/'scores.json').read_bytes(); x=json.loads(original);x[0]['hits'][0]+=1;dump(folder/'scores.json',x);dump(folder/'rehash.json',{'scores':digest(folder/'scores.json')});expect_bad(lambda:check(folder));(folder/'scores.json').write_bytes(original);(folder/'rehash.json').unlink()
 original=(folder/'report.txt').read_bytes();(folder/'report.txt').write_bytes(original+b'corrupted\n');dump(folder/'rehash.json',{'report':digest(folder/'report.txt')});expect_bad(lambda:check(folder));(folder/'report.txt').write_bytes(original);(folder/'rehash.json').unlink();check(folder)
 prod=json.loads((folder/'producer.json').read_text()); expect_bad(lambda:compare(json.loads((folder/'scores.json').read_text()),prod[:-1]));expect_bad(lambda:compare(json.loads((folder/'scores.json').read_text()),prod+[prod[0]]));prod[0]['counts']['S2']+=1;expect_bad(lambda:compare(json.loads((folder/'scores.json').read_text()),prod))
 elapsed=time.monotonic()-start; dump(R/'SUPPLEMENTARY_CONTROLS.json',{'result':'PASS','seconds':elapsed,'coverage':'serialized ciphertext, both reducers, groups, bounds, 2000 bootstrap, producer projection comparison, generated report, empty rebuild, rehashed score/report corruption, missing/duplicate/altered producer records, zero/positive count fixtures','chronology':'after historical pilot; no outcome-blind or pre-pilot claim'}); print(elapsed)
def historical(stage):
 d=G/stage; assert (d/'seal.json').exists(); own=json.loads((d/'scores.json').read_text()); src=r.SRC/'generated/main/main_scores.jsonl'; producer=[json.loads(x) for x in src.read_text().splitlines()]; c=compare(own,producer);dump(d/'audited_comparison.json',c);(d/'audited_report.txt').write_text(report(own,c)); print(c)
if __name__=='__main__':
 if sys.argv[1]=='controls':controls()
 else:historical(sys.argv[1])
