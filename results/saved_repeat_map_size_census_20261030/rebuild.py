import json, pathlib, collections
import census as c
c.clock('empty_storage_rebuild_before')
g=c.G/'independent_rebuild'
g.mkdir(exist_ok=False)
rows=[]
for z in c.load(c.G/'main/graphs.jsonl'):
 adj={p:set() for p in c.N};direct=set()
 for h in z['spans']:
  for n in range(h['length']):
   a=(h['i'],h['start']+n);b=(h['j'],h['other_start']+n);adj[a].add(b);adj[b].add(a);direct.add(tuple(sorted((a,b))))
 seen=set();groups=[]
 for v in c.N:
  if v in seen:continue
  queue=[v];seen.add(v);comp=[]
  while queue:
   x=queue.pop();comp.append(x)
   for y in adj[x]-seen:seen.add(y);queue.append(y)
  groups.append(sorted(comp))
 groups.sort();assert json.loads(json.dumps(groups))==z['classes']
 hist=collections.Counter(len(x) for x in groups);R=sum(k*n for k,n in hist.items() if k>1);J=sum(n for k,n in hist.items() if k>1)
 rows.append({'trial':z['trial'],'id':z['id'],'R':R,'J':J,'M':R-J,'singletons':hist[1],'classes':len(groups),'direct':len(direct),'closure':sum(len(x)*(len(x)-1)//2 for x in groups),'histogram':{str(k):v for k,v in sorted(hist.items())}})
original=json.loads((c.G/'main/rows.json').read_text()); assert len(rows)==len(original)==512
for a,b in zip(rows,original):
 for k,v in a.items():assert v==b[k]
for a,b in zip(rows,original):a['language']=b['language'];a['book']=b['book']
assert rows==original
(g/'rows.json').write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n')
s=c.summary(rows);(g/'summary.json').write_text(json.dumps(s,sort_keys=True,indent=2,allow_nan=False)+'\n');(g/'tables.md').write_text(c.markdown(s))
assert (g/'rows.json').read_bytes()==(c.G/'main/rows.json').read_bytes() and (g/'summary.json').read_bytes()==(c.D/'SUMMARY.json').read_bytes() and (g/'tables.md').read_bytes()==(c.D/'TABLES.md').read_bytes()
c.write('EMPTY_REBUILD.json',{'carriers':len(rows),'graph_builder':'standalone BFS constructed directly from raw spans','exact_partitions':True,'rows_summary_bootstrap_markdown_byte_identical':True})
c.clock('empty_storage_rebuild_checkpoint')
