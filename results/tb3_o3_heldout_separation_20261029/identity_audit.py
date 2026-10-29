#!/usr/bin/env python3
import collections, hashlib, json, pathlib
BASE=pathlib.Path('/Users/vycdev/code')
inputs=[('121',BASE/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','TB3'),('141',BASE/'NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/generated/confirm_packets.jsonl','TB3'),('166',BASE/'NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl','TB3'),('O3',BASE/'NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl','O3')]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
rows=[]
for cohort,path,arm in inputs:
 for line in path.open():
  q=json.loads(line)
  if q['id']!=arm:continue
  rows.append(dict(cohort=cohort,trial=q['trial'],language=q['language'],book=q['book']['id'],source=q.get('source_hash'),base=q.get('base_source_hash'),baseline=q.get('baseline_source_hash'),key=q.get('key_hash'),plaintext=digest(q['pt']),semantic_key=digest(q['key']),ciphertext=digest(q['S'])))
assert collections.Counter(r['cohort'] for r in rows)=={k:256 for k,_,_ in inputs}
parent=list(range(len(rows)))
def root(i):
 while parent[i]!=i:
  parent[i]=parent[parent[i]];i=parent[i]
 return i
def union(i,j):
 a,b=root(i),root(j)
 if a!=b:parent[b]=a
# source, base-source and plaintext identities all imply grouping; likewise keys.
for fields in [('source','base','baseline','plaintext'),('key','semantic_key'),('ciphertext',)]:
 lookup={}
 for i,r in enumerate(rows):
  for f in fields:
   v=r[f]
   if v is not None:
    if v in lookup:union(i,lookup[v])
    else:lookup[v]=i
groups=collections.defaultdict(list)
for i,r in enumerate(rows):groups[root(i)].append(r)
summary={'rows':len(rows),'cohorts':{},'groups':len(groups),'group_sizes':dict(collections.Counter(map(len,groups.values()))),'mixed_family_groups':sum(len({x['cohort']=='O3' for x in g})>1 for g in groups.values()),'cross_book_groups':sum(len({(x['language'],x['book']) for x in g})>1 for g in groups.values()),'repeated_source_hashes':{},'repeated_key_hashes':{}}
for cohort,_,_ in inputs:
 r=[x for x in rows if x['cohort']==cohort];summary['cohorts'][cohort]={'rows':len(r),'books':dict(collections.Counter(str((x['language'],x['book'])) for x in r))}
for field,out in [('source','repeated_source_hashes'),('base','repeated_source_hashes'),('baseline','repeated_source_hashes'),('plaintext','repeated_source_hashes'),('key','repeated_key_hashes'),('semantic_key','repeated_key_hashes'),('ciphertext','repeated_source_hashes')]:
 c=collections.Counter(r[field] for r in rows if r[field] is not None);summary[out][field]={'distinct':len(c),'reused':sum(v>1 for v in c.values()),'max':max(c.values(),default=0)}
print(json.dumps(summary,indent=2,sort_keys=True))
