#!/Users/vycdev/eyeloop/venv/bin/python
"""Reconstruct target and placements from sufficient tables only, never raw input."""
import json,pathlib,collections,math,time
from report714 import placement,markdown,qnearest
from report_controls714 import independent as independent_placement
from bootstrap714 import bootstrap
from independent714 import independent as independent_boot,render
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';start=time.monotonic();data=json.loads((P/'TARGET_COUNTS.json').read_text());bodies=data['bodies'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];lengths=[98,102,117,101,136,123,118,119,113];assert [b['name'] for b in bodies]==names and [b['length'] for b in bodies]==lengths
pooled=collections.Counter();per=[];byname={}
for b in bodies:
 c=collections.Counter();
 for u,v,n in b['directed_counts']:
  assert 0<=u<83 and 0<=v<83 and n>0 and (u,v) not in c;c[u,v]=n
 assert sum(c.values())==b['length']-1;pooled.update(c);T=sum(c.values());D=len(c);C=sum(n*(n-1)//2 for n in c.values());per.append({'T':T,'D':D,'C':C,'X':T-D});byname[b['name']]=c
T=sum(pooled.values());D=len(pooled);C=sum(n*(n-1)//2 for n in pooled.values());within=sum(x['C'] for x in per)
scalar={'T':T,'D':D,'C':C,'X':T-D,'within':within,'cross':C-within,'per':per,'repeated':sum(n>=2 for n in pooled.values()),'maximum':max(pooled.values(),default=0),'diagonal':sum(n for (u,v),n in pooled.items() if u==v)}
receipt=json.loads((P/'TARGET_RECEIPT.json').read_text());assert scalar==receipt['scalar']
legacy=json.loads((P.parents[1]/'results/lzw_pair_root_v1/ACTUAL_RESULT.json').read_text());checks=[]
for b in legacy['bodies']:
 # Reconcile exact canonical names and lengths, not positional east/west aliasing.
 c=byname[b['body']];obj=next(x for x in bodies if x['name']==b['body']);assert obj['length']==b['length'];types=sum(n>=2 for n in c.values());excess=sum(n-1 for n in c.values());assert (types,excess)==(b['repeated_pair_types'],b['duplicate_occurrences_after_first']);checks.append({'name':b['body'],'types':types,'excess':excess})
rows=[json.loads(line) for line in (G/'sufficient.jsonl').open()];target={'D':D,'C':C};tables=placement(rows,target);assert tables==independent_placement(rows,target);text=markdown(tables);assert text==render(tables)
a=bootstrap(rows,target);b=independent_boot(rows,target);assert a==b
for key,values in tables.items():
 for i,field in ((1,'D'),(2,'C')):
  points=sorted(d[i][2] for d in a[key] if d[i][2] is not None);values[field]['bootstrap_midquantile_95']=[qnearest(points,.025),qnearest(points,.975)];values[field]['undefined_draws']=len(a[key])-len(points)
(P/'PLACEMENTS.json').write_text(json.dumps(tables,sort_keys=True,indent=2)+'\n');(P/'PLACEMENTS.md').write_text(text);(G/'target_draws.json').write_text(json.dumps(a,separators=(',',':')))
(P/'TARGET_REBUILD.json').write_text(json.dumps({'status':'PASS','reconstructed_scalar':scalar,'legacy_within_body_reconciliation':checks,'legacy_total_repeated_types':sum(x['types'] for x in checks),'tables':len(tables),'all_2000_draws_equal':True,'markdown_equal':True,'raw_reads':0,'seconds':time.monotonic()-start},indent=2,sort_keys=True)+'\n')
