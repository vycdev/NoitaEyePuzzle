from gate import read_numeric
from harness import *
from compact import Compact, Deadline, MemoryLimit
import traceback

def parse(sig,n):
 r,s,u=sig.split('|');return dict(D=list(range(n)),r=[int(x) for x in r.split(',') if x],S=[int(x) for x in s.split(',') if x],U=[[int(x) for x in t.split(',') if x] for t in u.split(';') if t])
def fixed(k,unknown,deck=False):
 return dict(S=k['S'],r=k['r'],U=[None if i in unknown else u for i,u in enumerate(k['U'])],deck_unknown=deck)
def agrees(k,f):return k['S']==f['S'] and k['r']==f['r'] and all(u is None or k['U'][i]==u for i,u in enumerate(f['U']))
def enumerate_case(p,f,cap=180):
 c=Compact(p,'F2',cap=cap,fixed=f);out=set();count=0
 while True:
  z=c.solve()
  if z['status']=='UNSAT':break
  k=z['key'];assert agrees(k,f);replay(k,p);assert all(encrypt(k,b['pt'])==b['ct'] for b in p['known']);sig=signature(k);assert sig not in out;out.add(sig);count+=1;c.block_key()
 c.s.delete();return out,count

def bindings():
 clock('before tiny projected binding controls');rows=[]
 for n,A,m in ((5,2,1),(7,2,1),(9,1,1),(5,2,0),(5,2,2)):
  base=f'tiny_n{n}_a{A}_m{m}'
  anchor=parse((G/(base+'_0.brute.txt')).read_text().splitlines()[0],n)
  for bad in (0,1):
   label=base+f'_{bad}';p=read_numeric(G/(label+'.txt'));whole=set((G/(label+'.brute.txt')).read_text().splitlines())
   for count in (0,1,2):
    f=fixed(anchor,set(range(min(count,A))));expected={x for x in whole if agrees(parse(x,n),f)};actual,replayed=enumerate_case(p,f)
    rows.append(dict(fixture=label,unknown=count,expected=len(expected),actual=len(actual),equal=actual==expected,replayed=replayed));save('BINDING_TINY.json',rows);assert actual==expected,rows[-1]
  clock('checkpoint tiny '+base)
 save('BINDING_TINY.json',rows);clock('checkpoint projected sets complete')
 # Explicit coordinate change using a full-size cycle and partial supplied actions.
 p,k=full_key(364000000,27,True,lengths=(10,11,12));rng=random.Random(364000000);rng.shuffle(k['D'])
 for b in p['known']:b['ct']=encrypt(k,b['pt'])
 cases=[]
 for name,pp,ff,expected in [('valid',p,fixed(k,set(),True),'SAT')]:
  c=Compact(pp,'F2',cap=120,fixed=ff);z=c.solve();c.s.delete();assert z['status']==expected
  replay(z['key'],pp);assert agrees(z['key'],ff);cases.append(dict(name=name,status=z['status'],stats={a:b for a,b in z.items() if a!='key'}))
 # invalid supplied permutation with odd distance and excess distance
 for name,d in [('parity',1),('distance',10)]:
  kk=copy.deepcopy(k);sites=[x for x in range(83) if x not in k['r']][:d+1];t=list(range(83))
  for x,y in zip(sites,sites[1:]+sites[:1]):t[x]=y
  kk['U'][0]=[kk['S'][x] for x in t];pp=copy.deepcopy(p)
  for b in pp['known']:b['ct']=encrypt(kk,b['pt'])
  c=Compact(pp,'F2',cap=120,fixed=fixed(kk,set(),True));z=c.solve();c.s.delete();assert z['status']=='UNSAT';cases.append(dict(name=name,status=z['status']))
 pp=copy.deepcopy(p);pp['known'][1]=copy.deepcopy(pp['known'][0]);pp['known'][1]['ct'][0]=(pp['known'][1]['ct'][0]+1)%83
 c=Compact(pp,'F2',cap=120,fixed=fixed(k,set(),True));z=c.solve();c.s.delete();assert z['status']=='UNSAT';cases.append(dict(name='reset',status=z['status']))
 save('BINDING_FULL.json',cases);clock('checkpoint full-size controls')
 return rows,cases

def rehearsal():
 clock('before serialized route rehearsal');p,k=full_key(364000010,27,True,lengths=(5,6,7));f=fixed(k,set(),True)
 rows=[run_case('route_sat',p,f,'F2',90,'ROUTE'),run_case('route_timeout',p,f,'F2',.001,'ROUTE')];save('ROUTE_RECORDS.json',rows)
 result=finalize(rows,'ROUTE.json');table(result,'ROUTE_TABLE.md');assert [x['search']['status'] for x in result['cases']]==['SAT','UNKNOWN']
 rejected=[]
 for defect in ('duplicate','missing','corrupt'):
  bad=copy.deepcopy(rows)
  if defect=='duplicate':bad.append(copy.deepcopy(bad[0]))
  elif defect=='missing':bad[0]['seal']['path']='generated/does_not_exist.json'
  else:
   obj=json.loads((O/bad[0]['seal']['path']).read_text());obj['key']['U'][0][0]=obj['key']['U'][0][1];path=G/'route_corrupt.json';save(str(path.relative_to(O)),obj);bad[0]['seal'].update(path=str(path.relative_to(O)),sha256=sha(path),bytes=path.stat().st_size)
  try:finalize(bad,'generated/rejected.json')
  except (AssertionError,FileNotFoundError,ValueError):rejected.append(defect)
  else:raise AssertionError(defect)
 assert len(rejected)==3
 save('ROUTE_AUDIT.json',dict(status='PASS',rejected=rejected,timeout=True,memory_unknown='not yet exercised'));clock('checkpoint route rehearsal')

def plant(seed):
 p,k=full_key(seed);rng=random.Random(seed+1);rng.shuffle(k['D']);prefix=p['known'][0]['pt'][:24]
 for b in p['known']:b['pt'][:24]=prefix;b['ct']=encrypt(k,b['pt'])
 p['source']='uniform known tokens, shared prefix 24; lengths 98,102,117';return p,k

if __name__=='__main__':
 try:
  clock('before binding controls');bindings();rehearsal()
 except Exception:
  save('CONTROL_FAILURE.json',dict(status='FAIL',traceback=traceback.format_exc()));raise
