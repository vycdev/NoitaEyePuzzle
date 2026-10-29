import sys,json,csv,collections,hashlib
from census import load,finalize
from audit import audit
root='results/long_return_relations_redteam_20261029/'
rows=finalize(root+'generated/rows.jsonl',523);groups=collections.defaultdict(list)
for r in rows:groups[(r['id'],r['trial'])].append(r)
packets=load()
for p in packets:audit(p,groups[(p['id'],p['trial'])])
def key(r):return (r['id'],int(r['trial']),r['scope'],int(r['i']),int(r['j']),int(r['start']),int(r['stop']))
own={key(r):r for r in rows}
hist={};paths={}
base='/Users/vycdev/code/NoitaEyePuzzle-lane4/results/thirteen_run_theory_20261029/'
for r in csv.DictReader(open(base+'RUN_RELATIONS.csv')):
 ids={'Q4_148':'Q4','TB3_166':'TB3','O3_124':'O3'}
 if r['cohort'] not in ids:continue
 id=ids[r['cohort']];trial=int(r['trial'])
 if id=='TB3' and trial!=166000277 or id=='O3' and trial!=124200071:continue
 scope='body' if r['mode']=='full_body' else r['mode'];k=(id,trial,scope,int(r['i']),int(r['j']),int(r['start']),int(r['start'])+int(r['length']));assert k not in hist;hist[k]=r
for r in csv.DictReader(open(base+'PATH_DETAILS.csv')):
 ids={'Q4_148':'Q4','TB3_166':'TB3','O3_124':'O3'}
 if r['cohort'] not in ids:continue
 id=ids[r['cohort']]; trial=int(r['trial'])
 if id=='TB3' and trial!=166000277 or id=='O3' and trial!=124200071:continue
 k=(id,trial,'body' if r['mode']=='full_body' else r['mode'],int(r['i']),int(r['j']),int(r['start']),int(r['start'])+int(r['length']));paths[k]=r
missing=sorted(set(hist)-set(own));extra=sorted(set(own)-set(hist));diff=[]
for k in sorted(set(own)&set(hist)):
 a,b=own[k],hist[k];fields={'relation':(a['relation'],b['relation']),'fork':(a['fork'],int(b['first_mismatch'])),'clip_left':(str(a['clip_left']),b['clipped_left']),'clip_right':(str(a['clip_right']),b['clipped_right']),'support':(len(a['support']),int(b['support_start'])),'different_ticks':(sum(not x for x in a['plaintext_equal']),int(b['differing_plaintext_ticks']))}
 if k in paths:fields.update({'path_support':(len(a['support']),int(paths[k]['k'])),'path_h':(len(a['transported_right']),int(paths[k]['h']))})
 for name,(x,y) in fields.items():
  if x!=y:diff.append([k,name,x,y])
counts=collections.Counter((r['id'],r['scope'],r['relation']) for r in rows)
print(json.dumps({'audited_packets':len(packets),'audited_rows':len(rows),'historical_rows':len(hist),'historical_paths':len(paths),'missing':missing,'extra':extra,'disagreements':diff,'counts':{'|'.join(k):v for k,v in sorted(counts.items())}},indent=2))
if missing or extra or diff:sys.exit(1)
