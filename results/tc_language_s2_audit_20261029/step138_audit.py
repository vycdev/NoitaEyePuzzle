import json, hashlib, math, statistics, sys, datetime
from pathlib import Path
from collections import Counter
R=Path('results/tc_language_s2_audit_20261029'); G=R/'generated'
ROOT=Path('/Users/vycdev/code')
BASES=[ROOT/'NoitaEyePuzzle-lane2/results/two_class_deck_20261029',ROOT/'NoitaEyePuzzle-lane13/results/two_class_redteam_20261029',ROOT/'NoitaEyePuzzle-lane13/results/two_class_sequenced_redteam_20261029']
LOCAL=[Path('results/two_class_deck_20261029'),Path('results/two_class_redteam_20261029'),Path('results/two_class_sequenced_redteam_20261029')]
COHORTS=[('109-L2',0,2,109200000),('109-L3',0,3,109200000),('113-L3',1,3,113200000),('126-L3',2,3,126200000)]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def clock(stage):
 with (R/'CLOCK.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})+'\n')
def rows(p):
 with p.open() as f:
  for l in f: yield json.loads(l)
def balanced(base):
 groups=[[],[]]
 while min(map(len,groups))<128:
  g=0 if base%9<3 else 1
  if len(groups[g])<128:groups[g].append(base)
  base+=1
 return [v for pair in zip(*groups) for v in pair]
def count(arr):
 out=[]
 for i in range(len(arr)):
  for j in range(i+1,len(arr)):
   a,b=arr[i],arr[j]; n=min(len(a),len(b)); d=0
   while d<n and a[d]==b[d]:d+=1
   if d==0 or d==n:continue
   end=min(n,d+33); hits=sum(a[k]==b[k] for k in range(d+1,end))
   out.append((i,j,d,d+1,end,hits))
 return sum(x[-1] for x in out),sum(x[4]-x[3] for x in out),out
def summary(v):
 s=sorted(v); n=len(s); lo=math.ceil(.025*n); hi=math.ceil(.975*n)
 return dict(n=n,min=s[0],median=statistics.median(s),max=s[-1],ranks=[lo,hi],central95=[s[lo-1],s[hi-1]],le=sum(x<=66 for x in s),eq=sum(x==66 for x in s),ge=sum(x>=66 for x in s),contains=s[lo-1]<=66<=s[hi-1])
def independent(v):
 freq=Counter(v); n=sum(freq.values()); targets=((n+39)//40,(39*n+39)//40); found=[]
 for target in targets:
  cum=0
  for k in sorted(freq):
   cum+=freq[k]
   if cum>=target: found.append(k);break
 return dict(ranks=list(targets),central95=found,le=sum(c for k,c in freq.items() if k<=66),eq=freq[66],ge=sum(c for k,c in freq.items() if k>=66),contains=found[0]<=66<=found[1])
def authenticate():
 pins=[]
 for base,local in zip(BASES,LOCAL):
  pp=local/'PROTOCOL.json'; expected=(local/'PROTOCOL.sha256').read_text().split()[0]; assert sha(pp)==expected
  man=local/'GENERATED_MANIFEST.json'; m=json.loads(man.read_text())
  pins.extend([dict(path=str(pp),sha256=sha(pp),bytes=pp.stat().st_size),dict(path=str(man),sha256=sha(man),bytes=man.stat().st_size)])
  for name in ['confirm_jobs.json','confirm_packets.jsonl','confirm_scores.jsonl']:
   entries=[x for x in m['files'] if x['path'].endswith('/generated/'+name)]; assert len(entries)==1
   p=base/'generated'/name; e=entries[0]; assert p.stat().st_size==e['bytes'] and sha(p)==e['sha256'],str(p)
   pins.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
 return pins
def load():
 books=json.loads((LOCAL[0]/'PROTOCOL.json').read_text())['source']['books']; assert len(books)==9
 datasets=[]
 for b in BASES:
  jobs=json.loads((b/'generated/confirm_jobs.json').read_text()); packets=list(rows(b/'generated/confirm_packets.jsonl')); scores=list(rows(b/'generated/confirm_scores.jsonl'))
  assert len(jobs)==len(packets)==len(scores)==512
  datasets.append((jobs,packets,scores))
 result={}
 for name,idx,level,base in COHORTS:
  jobs,packets,scores=datasets[idx]; selected=[]; seen=set(); expected=set(balanced(base))
  for job,p,s in zip(jobs,packets,scores):
   if job['level']!=level:continue
   t=job['trial']; assert t not in seen and t in expected;seen.add(t)
   assert job['m']==p['m']==16 and p['level']==s['level']==level and p['trial']==s['trial']==t and job['c']==p['c']
   if idx==0: assert job['id']==p['id']==s['id']==f'TC-m16-L{level}'
   bk=books[t%9]; lang=bk['language']; bid=bk['book']; assert p['book']['id']==bid and p['book']['language']==lang and p['language']==s['language']==lang
   assert (s['book']['id'] if isinstance(s['book'],dict) else s['book'])==bid
   assert isinstance(p['book']['start'],int) and p['book']['start']>=0 and len(p['S'])==9
   selected.append((t,lang,p,s))
  assert seen==expected and Counter(x[1] for x in selected)=={'en':128,'fi':128}
  result[name]=selected
 return result
def check(q):
 t,lang,p,s=q; total,opp,rr=count(p['S']); stored=p['values']['rows']
 assert len(rr)==len(stored)
 for a,b in zip(rr,stored): assert a==(b['i'],b['j'],b['divergence'],b['start'],b['end'],b['count'])
 assert total==p['values']['S2']==s['S2'] and opp==sum(x['end']-x['start'] for x in stored)
 return dict(trial=t,language=lang,S2=total,opportunities=opp)
def fixtures():
 def pair(length,hits,div=1):
  a=list(range(length));b=a.copy();b[div]=-1
  for k in range(div+1,length):
   if k-div not in hits:b[k]=-1-k
  return [a,b]
 for hits,n,expect in [(set(),40,0),({1},40,1),({8},40,1),({32},40,1),({33},40,0),({1,8,32,33},40,3)]: assert count(pair(n,hits))[0]==expect
 assert count(pair(5,{1},3))[:2]==(1,1)
 assert count([[1,2],[1,2,3]])[:2]==(0,0)
 assert count([[1,2,3],[9,2,3]])[:2]==(0,0)
 assert count(pair(40,{8},4))[:2]==(1,32)
 for n in [128,256]:
  for lo,hi,inside in [(65,67,True),(66,70,True),(60,66,True),(67,70,False),(60,65,False)]:
   x=[lo]*(n//2)+[hi]*(n//2); a=summary(x); b=independent(x); assert a['contains']==inside and all(a[k]==b[k] for k in b)
   assert a['ranks']==([4,125] if n==128 else [7,250])
if __name__=='__main__':
 phase=sys.argv[1]; clock('before '+phase)
 if phase=='freeze':
  pins=authenticate(); protocol={'start_utc':'2026-10-29T14:32:37Z','deadline_awake_seconds':7200,'inputs':pins,'cohorts':COHORTS,'selection':'Exact balanced trial schedule, two TC cells in 109 and level 3 TC in 113/126; exclude uniform; verify jobs, scores, packet metadata and source book manifest trial modulo 9.', 'counter':'Each unordered pair with first mismatch d>0 and d<min length; inspect positions d+1 through min(d+32,last), inclusive; sum equalities and opportunities. Identical-prefix censored and zero-prefix pairs excluded as historical counter.', 'summary':'Inclusive ranks ceil(.025n), ceil(.975n); S2=66 containment; no interpolation; independently frequency-count order statistics and classes.', 'precheck':'Hand fixtures and first two EN and first two FI in each cohort in saved order; compare every saved row count and opportunity before bulk.', 'code_sha256':sha(Path(__file__))}
  save(R/'PROTOCOL.json',protocol); (R/'PROTOCOL.sha256').write_text(sha(R/'PROTOCOL.json')+'\n')
 elif phase=='precheck':
  assert sha(R/'PROTOCOL.json')==(R/'PROTOCOL.sha256').read_text().strip(); assert sha(Path(__file__))==json.loads((R/'PROTOCOL.json').read_text())['code_sha256']; authenticate(); fixtures(); data=load(); checks={}
  for name,items in data.items(): checks[name]=[check(q) for lang in ('en','fi') for q in [x for x in items if x[1]==lang][:2]]
  save(R/'PRECHECK_PASS.json',{'status':'PASS','protocol_sha256':sha(R/'PROTOCOL.json'),'fixtures':'PASS','records':checks}); (R/'PRECHECK_PASS.sha256').write_text(sha(R/'PRECHECK_PASS.json')+'\n')
 elif phase=='bulk':
  assert sha(R/'PRECHECK_PASS.json')==(R/'PRECHECK_PASS.sha256').read_text().strip(); assert sha(Path(__file__))==json.loads((R/'PROTOCOL.json').read_text())['code_sha256']; authenticate(); data=load(); results={}; raw=[]
  for name,items in data.items():
   rec=[check(q) for q in items];raw.extend([dict(cohort=name,**x) for x in rec]); results[name]={}
   for lang in ('pooled','en','fi'):
    v=[r['S2'] for r in rec if lang=='pooled' or r['language']==lang]; a=summary(v);b=independent(v); assert all(a[k]==b[k] for k in b);results[name][lang]=a
  with (G/'recounts.jsonl').open('w') as f:
   for x in raw:f.write(json.dumps(x,sort_keys=True)+'\n')
  save(R/'COUNTS.json',results);save(R/'BULK_RECEIPT.json',{'status':'COUNT AUDIT COMPLETE','records':len(raw),'opportunity_and_S2_agreements':len(raw),'independent_order_and_classifications':'PASS','recounts':{'path':str(G/'recounts.jsonl'),'bytes':(G/'recounts.jsonl').stat().st_size,'sha256':sha(G/'recounts.jsonl')},'protocol_sha256':sha(R/'PROTOCOL.json'),'precheck_sha256':sha(R/'PRECHECK_PASS.json')})
 else: raise ValueError(phase)
 clock('after '+phase)
