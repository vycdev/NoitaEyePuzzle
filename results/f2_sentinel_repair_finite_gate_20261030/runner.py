import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import json, time, hashlib, itertools, pathlib, sys, copy, traceback
import oracle as o
from compact import Compact, Deadline, MemoryLimit, canonical_pairs
P=pathlib.Path(__file__).parent;G=P/'generated';G.mkdir(exist_ok=True)
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def clock(stage):
 import datetime
 print(datetime.datetime.now(datetime.timezone.utc).isoformat(),stage,flush=True)
def repr_test():
 rows=[]
 for n in range(2,7):
  for m in range(5):
   legal=set(o.domain(n,m));f1=[]
   # All canonical increasing larger endpoints, including identity padding.
   for d in range(m+1):
    if (m-d)%2:continue
    for bs in itertools.combinations(range(1,n),d):
     for aa in itertools.product(*(range(b) for b in bs)):
      p=tuple(range(n))
      for a,b in zip(aa,bs):
       t=list(range(n));t[a],t[b]=t[b],t[a];p=o.compose(p,t)
      f1.append(p)
      assert canonical_pairs(list(p))==list(zip(aa,bs))
   f2=[]
   for p in itertools.permutations(range(n)):
    sites=[i for i in range(n) if p[i]!=i]
    if len(sites)<=min(2*m,n):
     ranks=tuple(sites.index(p[i]) for i in sites);assert len(set(ranks))==len(sites) and all(i!=r for i,r in enumerate(ranks))
     if o.distance(p)<=m and (m-o.distance(p))%2==0:f2.append(p)
   assert len(f1)==len(set(f1)) and len(f2)==len(set(f2)) and set(f1)==set(f2)==legal
   rows.append(dict(n=n,m=m,count=len(legal)))
 return rows
def compact(p,enc,cap):
 start=time.monotonic();out=[];c=None;status='INCOMPLETE';stats={}
 try:
  c=Compact(p,enc,cap=cap)
  while True:
   z=c.solve()
   if z['status']=='UNSAT':status='COMPLETE';break
   k=z['key'];o.replay(k,p);sig=o.signature(k)
   if sig in out:raise ValueError('duplicate projection')
   out.append(sig);c.block_key()
  stats=c.stats()
 except (Deadline,MemoryLimit):status='INCOMPLETE'
 finally:
  if c:c.s.delete()
 return dict(status=status,keys=sorted(out),seconds=time.monotonic()-start,stats=stats)
def run_case(label,p,cap=180):
 clock('before '+label);start=time.monotonic();keys,complete=o.enumerate_keys(p,cap);oracle=dict(status='COMPLETE' if complete else 'INCOMPLETE',keys=keys,seconds=time.monotonic()-start)
 result={'id':label,'observation':p,'oracle':oracle}
 for enc in ('F1','F2'):result[enc]=compact(p,enc,cap)
 save(G/(label+'.json'),result);clock('checkpoint '+label)
 return result
def reduce(rows,expected):
 assert set(x['id'] for x in rows)==set(expected) and len(rows)==len(expected),'missing/duplicate case'
 summary=[]
 for x in rows:
  p=x['observation'];row={'id':x['id']}
  for typ in ('oracle','F1','F2'):
   a=x[typ];ks=a['keys'];assert len(ks)==len(set(ks)),'duplicate projection'
   for sig in ks:
    s,r,u=json.loads(sig);o.replay(dict(D=list(range(p['N'])),S=s,r=r,U=u),p)
   row[typ]={'status':a['status'],'count':len(ks),'seconds':a['seconds']}
  for enc in ('F1','F2'):
   a=set(x['oracle']['keys']);b=set(x[enc]['keys']);both=x['oracle']['status']==x[enc]['status']=='COMPLETE'
   row[enc]['equal']=a==b if both else None;row[enc]['oracle_only']=min(a-b,default=None);row[enc]['compact_only']=min(b-a,default=None)
  summary.append(row)
 return summary
def main():
 phase=sys.argv[1];clock('before '+phase)
 if phase=='representation':save(P/'ACTION_REPRESENTATIONS.json',repr_test())
 elif phase=='pilot':
  p=o.parse(G/'tiny_n5_a2_m1_0.txt');a=run_case('pilot_original',p)
  p,_=o.fresh(367000000,4,1);b=run_case('pilot_fresh',p);bad=copy.deepcopy(p);bad['known'][1]['ct'][0]=(bad['known'][1]['ct'][0]+1)%4;c=run_case('pilot_bad',bad)
  rows=[a,b,c];r=reduce(rows,[x['id'] for x in rows]);assert all(t['oracle']['status']=='COMPLETE' and all(t[e]['status']=='COMPLETE' and t[e]['equal'] for e in ('F1','F2')) for t in r)
  # Fault injection passes through the actual reducer and physical replay.
  faults={}
  for name in ('duplicate','missing','bad_action','altered_observation'):
   z=copy.deepcopy(rows)
   if name=='duplicate':z[0]['F1']['keys'].append(z[0]['F1']['keys'][0])
   if name=='missing':z.pop()
   if name=='bad_action':
    k=json.loads(z[0]['F1']['keys'][0]);k[2][0][0]=k[2][0][1];z[0]['F1']['keys'][0]=json.dumps(k,separators=(',',':'))
   if name=='altered_observation':z[0]['observation']['known'][0]['ct'][0]=(z[0]['observation']['known'][0]['ct'][0]+1)%z[0]['observation']['N']
   # Serialize and recalculate a hash: rejection is semantic, not a stale seal.
   f=G/('fault_'+name+'.json');save(f,z);h=digest(f)
   try:reduce(json.loads(f.read_text()),[x['id'] for x in rows]);faults[name]={'rejected':False,'sha256':h}
   except (AssertionError,ValueError,IndexError):faults[name]={'rejected':True,'sha256':h}
  assert all(x['rejected'] for x in faults.values())
  save(P/'PILOT.json',dict(rows=r,faults=faults,forecast_note='pilot maxima do not predict larger N9; census cap controls apply'))
 elif phase=='census':
  rows=[]
  for n,a,m in [(5,2,1),(7,2,1),(9,1,1),(5,2,0),(5,2,2)]:
   for bad in (0,1):
    name=f'tiny_n{n}_a{a}_m{m}_{bad}';rows.append(run_case(name,o.parse(G/(name+'.txt'))))
  rejects=[]
  for i in range(8):
   n,m=[(4,1),(4,1),(4,2),(4,2),(5,1),(5,1),(5,2),(5,2)][i];p,rej=o.fresh(367100000+i,n,m);rejects.append(rej)
   rows.append(run_case(f'fresh_{i}_0',p));b=copy.deepcopy(p);b['known'][1]['ct'][0]=(b['known'][1]['ct'][0]+1)%n;rows.append(run_case(f'fresh_{i}_1',b))
  save(P/'CENSUS.json',dict(rows=reduce(rows,[x['id'] for x in rows]),rejections=rejects))
 elif phase=='rebuild':
  data=json.loads((P/'CENSUS.json').read_text());rows=[]
  for row in data['rows']:
   name=row['id'];x=json.loads((G/(name+'.json')).read_text());p=x['observation']
   if name.startswith('fresh'):
    _,i,b=name.split('_');n,m=[(4,1),(4,1),(4,2),(4,2),(5,1),(5,1),(5,2),(5,2)][int(i)];p2,rej=o.fresh(367100000+int(i),n,m)
    if b=='1':p2['known'][1]['ct'][0]=(p2['known'][1]['ct'][0]+1)%n
    assert p==p2 and rej==data['rejections'][int(i)]
   else:assert p==o.parse(G/(name+'.txt'))
   keys,complete=o.enumerate_keys(p,180);assert keys==x['oracle']['keys'] and complete==(x['oracle']['status']=='COMPLETE');rows.append(x)
  assert reduce(rows,[x['id'] for x in data['rows']])==data['rows']
  save(P/'REBUILD.json',{'status':'PASS','cases':len(rows),'domains':repr_test(),'sealed_compact_outputs_reused':True})
 clock('checkpoint '+phase)
if __name__=='__main__':main()
