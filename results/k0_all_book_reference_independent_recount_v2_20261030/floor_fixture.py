import copy,json,statistics
from pathlib import Path
import recount as r, historical as h
P=Path(__file__).resolve().parent; names=['passages','max_offsets','extras','closures','noncommuting','triangle_agreements']; floors=[18,13,4,69,119,25]
rows=r.fixture(False);scores=[]
for i,row in enumerate(rows):
 graph=dict(zip(names,floors));graph.update(closure_status='UNKNOWN' if i==0 else 'AT_LEAST',triangle_failures=1 if i==1 else 0)
 hits={k:(graph[k]>=v and not(k=='closures' and graph['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and graph['triangle_failures'])) for k,v in zip(names,floors)}
 scores.append({**row,'graph':graph,'hits':hits,'joint':all(hits.values())})
summary={'tables':{},'language':{},'paired':[]};supp={'books':{}}
for size in (8,16):
 cohorts=[]
 for start in range(0,384,size):
  block=scores[start:start+size];cohorts.append({'S2':statistics.median(v['S2'] for v in block),'E8':statistics.median(v['E8'] for v in block),'joint':sum(v['joint'] for v in block),'unknown':sum(v['graph']['closure_status']=='UNKNOWN' for v in block)})
 summary['tables'][str(size)]={'cohorts':cohorts}
for i in range(24):
 a,b=summary['tables']['8']['cohorts'][2*i:2*i+2];u=summary['tables']['16']['cohorts'][i]
 summary['paired'].append({'S2_union':u['S2'],'E8_union':u['E8'],'S2_difference':abs(a['S2']-b['S2']),'E8_difference':abs(a['E8']-b['E8'])})
for category,target,sel in [('language',summary['language'],lambda v:v['language']),('book',supp['books'],lambda v:str(v['book']['id']))]:
 for name in set(sel(v) for v in scores):
  part=[v for v in scores if sel(v)==name];target[name]={'n':len(part),'joint':sum(v['joint'] for v in part),'unknown':sum(v['graph']['closure_status']=='UNKNOWN' for v in part),'floor_pass':{k:sum(v['hits'][k] for v in part) for k in names}}
assert not h.shared_floors(scores,summary,supp)
for what in ('hit','joint','cohort','book','paired'):
 a=copy.deepcopy(scores);b=copy.deepcopy(summary);c=copy.deepcopy(supp)
 if what=='hit':a[0]['hits']['closures']=True
 if what=='joint':a[1]['joint']=True
 if what=='cohort':b['tables']['8']['cohorts'][0]['joint']+=1
 if what=='book':c['books']['1400']['joint']+=1
 if what=='paired':b['paired'][0]['S2_union']+=1
 assert h.shared_floors(a,b,c)
r.save(P/'FLOOR_FIXTURE.json',{'status':'PASS','groups':384,'checks':['UNKNOWN closure','triangle conflict','shared hits and joint','cohort language and book sums','paired unions and differences','five injected mutations rejected']})
print('PASS')
