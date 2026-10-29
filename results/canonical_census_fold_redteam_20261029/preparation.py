import itertools,json,math,time,hashlib,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from independent import lag,marginals,rank,maximal_windows

def valid(a,b):
 return len(set(zip(a,b)))==len(set(a))==len(set(b))
checks=0
for n in range(1,6):
 for a in itertools.product(range(2),repeat=n):
  for b in itertools.product(range(2),repeat=n):
   expected=[]
   for i in range(n):
    for j in range(i+1,n+1):
     if valid(a[i:j],b[i:j]) and (i==0 or not valid(a[i-1:j],b[i-1:j])) and (j==n or not valid(a[i:j+1],b[i:j+1])): expected.append((i,j))
   assert maximal_windows(a,b)==expected,(a,b,expected,maximal_windows(a,b)); checks+=1
assert lag([[1,2,3,4],[1,9,3]])[1][:3]==[1,0,0]
assert lag([[1,2],[1,2]])[1]==[0]*64
assert marginals([0,0,0,0],[1]*4)==[None]*4
assert marginals([1,1,0,0],[1]*4)[3]==math.inf
assert marginals([0,0,1,0],[1]*4)[3] is None
r=rank([1,2,2,3],2); assert (r['lower_count'],r['upper_count'],r['contains'])==(3,3,True)
start=time.monotonic(); root=Path('results/canonical_census_fold_redteam_20261029'); pins=json.loads((root/'ALLOWLIST.json').read_text()); details=[]
for x in pins:
 if not x['path'].endswith('packets.jsonl'):continue
 p=Path(x['path']); s=Path(str(p).replace('packets.jsonl','scores.jsonl'))
 scores={}
 for line in s.open():
  q=json.loads(line); scores[(q.get('id'),q.get('control'),q['trial'])]=q
 groups={}
 for line in p.open():
  q=json.loads(line); k=(q.get('id'),q.get('control')); groups.setdefault(k,[]).append(q)
 for k,rows in groups.items():
  for q in sorted(rows,key=lambda z:z['trial'])[:2]:
   score=scores.get((q.get('id'),q.get('control'),q['trial'])); c,o,b,bo=lag(q['S'])
   # Saved producer field availability differs; missing fields stay unverified.
   fields={}
   if score is not None:
    for name,value in [('lag_counts',c),('opportunities',o),('bins',b),('S2',sum(b[:4])),('E8',(b[0]+b[1])/sum(b[:4]) if sum(b[:4]) else None)]:
     if name in score:
      other=score[name]; fields[name]=(abs(value-other)<=1e-9 if isinstance(value,(float,int)) and isinstance(other,(float,int)) else value==other)
   details.append({'file':str(p),'id':k[0],'control':k[1],'trial':q['trial'],'fields':fields})
seconds=time.monotonic()-start
out={'utc':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'maximality_exhaustive_cases':checks,'pilot_rows':len(details),'pilot_groups':len({(d['file'],d['id'],d['control']) for d in details}),'pilot_seconds_including_json_load':seconds,'all_available_lag_fields_agree':all(all(x['fields'].values()) for x in details),'pilot':details,'preparation_complete':False,'missing':['full detector and physical scatter implementation','full scalar/structure and cohort verifier','positive/negative cohort-v5, corrupt arrows and verdict fixtures','full export/hash/finalizer rehearsal']}
(root/'PREPARATION_PARTIAL.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ('pilot','missing')},indent=2))
