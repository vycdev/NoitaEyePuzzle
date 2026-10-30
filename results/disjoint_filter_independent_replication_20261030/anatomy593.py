import collections,datetime,hashlib,json
from pathlib import Path
from run593 import D,G,clock,save
clock('anatomy_before')
packets=[json.loads(x) for x in (G/'main'/'packets.jsonl').read_text().splitlines()]
prov=json.loads((G/'main'/'provenance.json').read_text());assert len(packets)==len(prov)==128
out={}
for arm in ('DICE24','K0'):
 c=collections.Counter()
 for q,p in zip(packets,prov):
  if q['id']!=arm:continue
  for e in p['edges']:
   if 'F' not in e['retained']:continue
   c['retained']+=1
   c['local_equal']+=e['local_equal'];c['guaranteed']+=e['guaranteed'];c['cross']+=e['cross']
   c['local_without_strict_guarantee']+=e['local_equal'] and not e['guaranteed']
   c['without_local_equal']+=not e['local_equal']
   c['multiple_body_pairs']+=len({tuple(w[:2]) for w in e['windows']})>1
 out[arm]=dict(c)
for a,b in zip(packets[::2],packets[1::2]):
 assert a['trial']==b['trial'] and a['pt']==b['pt'] and a['source_hash']==b['source_hash'] and a['book']==b['book']
save('ANATOMY.json',{'main':out,'paired_plaintexts_and_source_hashes_match':64,'classification':'Independent physical deck/current covariance per arrow; unique unordered edges per carrier.'});clock('anatomy_checkpoint')
