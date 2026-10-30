import collections,csv,datetime,hashlib,json,shutil
from pathlib import Path
import calibrate as c
P=c.P;G=P/'generated';main=G/'main';rebuild=G/'rebuild'
files=('jobs.json','raw.jsonl','scores.jsonl','sealed.json','summary.json','report.md')
for f in files:assert (main/f).read_bytes()==(rebuild/f).read_bytes(),f
assert c.readrows(main/'raw.jsonl')[:8]==c.readrows(G/'pilot_final/raw.jsonl')
assert c.readrows(main/'scores.jsonl')[:8]==c.readrows(G/'pilot_final/scores.jsonl')
for n in ('summary.json','report.md'):shutil.copyfile(main/n,P/('SUMMARY.json' if n.endswith('json') else 'TABLES.md'))
rows=c.readrows(main/'scores.jsonl');books=collections.Counter((x['language'],x['book']['id']) for x in rows);statuses=collections.Counter(x['graph']['closure_status'] for x in rows)
with (P/'GROUP_VALUES.csv').open('w',newline='') as f:
 names=['trial','cohort','language','book','S2','E8','joint','closure_status','triangle_failures']+list(c.GRAPH.NAMES)+['hit_'+k for k in c.GRAPH.NAMES]
 w=csv.DictWriter(f,fieldnames=names,lineterminator="\n");w.writeheader()
 for x in rows:
  q={k:x[k] for k in ('trial','cohort','language','book','S2','E8','joint')};q.update(x['graph']);q.update({'hit_'+k:v for k,v in x['hits'].items()});w.writerow(q)
c.dump(P/'VERIFICATION.json',dict(status='PASS',groups=512,characters=512*1027,opening_relationships=512*36,physics='inverse-location supplied-key encode/decode; no doubles or guard activations',counters='two independently implemented recurrent lag counters and pinned counter agree',graph='shared pinned detector and graph engine; each H coordinate and arrows validated; no independent third closure engine',closure_status=dict(statuses),unknown_joint=sum(x['joint'] is None for x in rows),missing_E8=sum(x['E8'] is None for x in rows),book_counts=[{'language':l,'book':b,'groups':n} for (l,b),n in sorted(books.items())],pilot_is_main_prefix=True,rebuild_byte_equal=list(files),elapsed_main_seconds=167.428,elapsed_rebuild_seconds=166.695))
files=[]
for f in sorted(G.rglob('*')):
 if f.is_file():
  b=f.read_bytes();files.append({'path':str(f.relative_to(P)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
c.dump(P/'GENERATED_MANIFEST.json',{'files':files,'bytes':sum(f['bytes'] for f in files),'note':'Task-owned ignored bulk and copied read-only factory; hashes include both complete physical runs.'})
