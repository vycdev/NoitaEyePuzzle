#!/usr/bin/env python3
import json,csv,statistics,math,hashlib
from collections import defaultdict,Counter
from rebuild import GEN,OUT,packet_rows,clock,pin
from audit import read
clock('table reconstruction start'); rows=read(GEN/'full.jsonl');cells=defaultdict(list)
for x in rows:
 for lang in ('all',x['language']):cells[(x['id']+('-null' if x['control'] else ''),lang)].append(x)
def stats(v):
 s=sorted(v);n=len(s);return [n,sum(s),sum(s)/n,statistics.median(s),s[math.ceil(.025*n)-1],s[math.ceil(.975*n)-1]]
with (OUT/'TABLES.csv').open('w') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(['cell','language','metric','n','total','mean','median','low_rank','high_rank'])
 for (cell,lang),zs in sorted(cells.items()):
  w.writerow([cell,lang,'S2',*stats([x['S2'] for x in zs])])
  for measure in ('counts','early','last'):
   for r in ('R2','R3','different_reader'):
    for c in 'AMOB':
     tag=r+'|'+c;w.writerow([cell,lang,measure+'|'+tag,*stats([x[measure].get(tag,0) for x in zs])])
ids=[]
for q in packet_rows():
 def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 ids.append({'id':q['id'],'trial':q['trial'],'control':q['control'],'language':q['language'],'mechanism':q['mechanism'],'source_level':q['source_level'],'key_sha256':digest(q['key']),'plaintext_sha256':digest(q['pt']),'ciphertext_sha256':digest(q['S']),'events_sha256':digest([q['baseline_events'],q['edits']]),'source_hash':q['source_hash']})
(GEN/'packet_identity_pins.json').write_text(json.dumps(ids,indent=2)+'\n')
counts=Counter()
for x in rows:
 for key,v in x['counts'].items():counts[key.split('|')[0]]+=v
out={'packets':len(rows),'opportunities':sum(len(x['opportunities']) for x in rows),'return_relations':dict(counts),'packet_identities':pin(GEN/'packet_identity_pins.json'),'table':pin(OUT/'TABLES.csv')}
(OUT/'SUMMARY.json').write_text(json.dumps(out,indent=2)+'\n');clock('table reconstruction checkpoint');print(json.dumps(out))
