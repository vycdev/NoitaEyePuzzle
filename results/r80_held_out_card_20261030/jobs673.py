"""Write proposed paired jobs only; does not generate a cohort or freeze a protocol."""
import collections,hashlib,json,pathlib
D=pathlib.Path(__file__).resolve().parent
books=json.loads((D.parent/'r63_held_out_card_20261030/reused611/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
def balanced(start,n):
 buckets=[[],[]];i=start
 while min(map(len,buckets))<n//2:
  j=0 if i%9<3 else 1
  if len(buckets[j])<n//2:buckets[j].append(i)
  i+=1
 return [v for pair in zip(*buckets) for v in pair]
res={}
for name,base,n in [('pilot',673100000,64),('main',673200000,4096)]:
 ts=balanced(base,n);assert len(ts)==len(set(ts))==n
 jobs=[{'id':arm,'trial':t,'stage':name,'null':False,'book':books[t%9]['book'],'language':books[t%9]['language']} for t in ts for arm in ('R_8_0','K0')]
 counts=collections.Counter((books[t%9]['language'],books[t%9]['book']) for t in ts)
 for lang in ('en','fi'):
  z=[v for (l,_),v in counts.items() if l==lang];assert len(z)==(3 if lang=='en' else 6) and max(z)-min(z)<=1 and sum(z)==n//2
 assert all(jobs[i]['trial']==jobs[i+1]['trial'] and jobs[i]['book']==jobs[i+1]['book'] for i in range(0,len(jobs),2))
 p=D/'generated'/f'{name}_proposed_jobs.json';p.write_text(json.dumps(jobs,sort_keys=True,separators=(',',':'))+'\n')
 res[name]={'blocks':n,'packets':len(jobs),'book_blocks':{f'{a}:{b}':v for (a,b),v in sorted(counts.items())},'path':str(p.relative_to(D)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
(D/'JOBS_PROPOSED.json').write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
