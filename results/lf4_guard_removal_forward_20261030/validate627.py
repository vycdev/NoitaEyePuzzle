import json,collections,datetime,pathlib,hashlib
from recount627 import recount
from reducers627 import score
from process627 import validate
from report627 import render
from bootstrap627 import boot
D=pathlib.Path('results/lf4_guard_removal_forward_20261030');G=D/'generated'
packets=[json.loads(s) for s in open(G/'main_packets.jsonl')]; rows=[json.loads(s) for s in open(G/'main_rows.jsonl')]; regenerated=[json.loads(s) for s in open(G/'validation_packets.jsonl')]
lookup={(p['trial'],p['arm']):p for p in packets};row={(r['trial'],r['arm']):r for r in rows}
for p in regenerated:
 k=(p['trial'],p['arm']);assert p==lookup[k];assert validate(p);r=score(p);assert r==row[k]
 slow=recount(p)
 for name,value in slow.items():
  if value!=r[name]:raise AssertionError((k,name,value,r[name]))
j,m=render(rows);assert j==json.load(open(D/'MAIN_REPORT.json'));assert m==(D/'MAIN_REPORT.md').read_text();assert boot(rows)==json.load(open(D/'MAIN_BOOTSTRAP.json'))
pairs=collections.defaultdict(dict)
for p in packets:pairs[p['trial']][p['arm']]=p
book=collections.Counter(); attempts=collections.Counter();same=0;opening_changed=0
for trial,v in pairs.items():
 a,b=v['NG'],v['guard'];assert a['source_hash']==b['source_hash'] and a['key_hash']==b['key_hash'] and a['pt']==b['pt'] and a['key']==b['key'];book[(a['language'],str(a['book']['id']))]+=1
 attempts['source_extra']+=a['source_attempts']-1
 attempts['key_extra']+=sum(x-1 for x in a['key_attempts'])
 attempts['core_extra']+=sum(x-1 for x in a['core_attempts'])
 opening_changed+=row[(trial,'NG')]['prefix_lengths']!=row[(trial,'guard')]['prefix_lengths']
 same+=a['S']==b['S']
print(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'regenerated_blocks':len(regenerated)//2,'packets_exact':len(regenerated),'independent_recount':'PASS','canonical_tables_and_bootstrap':'PASS','paired_source_key':'PASS','books':[{ 'language':k[0], 'book_id':int(k[1]),'count':v} for k,v in book.items()],'additional_proposals':attempts,'blocks_opening_lengths_changed':opening_changed,'blocks_identical_packets':same,'status':'PASS'},indent=2))
