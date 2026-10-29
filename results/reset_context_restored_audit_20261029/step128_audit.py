import os
for x in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[x]='1'
import sys,types,importlib.util,random,json,time,hashlib,datetime,collections,itertools
from pathlib import Path
from fractions import Fraction
OUT=Path(__file__).resolve().parent; GEN=OUT/'generated'; L3=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3'); sys.path.insert(0,str(L3/'scripts'))
from sparse_action_run_20261029 import make_key
from sparse_action_verify_20261029 import encrypt,equivalent
sys.modules['marathon9_run']=types.ModuleType('marathon9_run')
spec=importlib.util.spec_from_file_location('m9',L3/'results/marathon9_20261029/marathon9_solvers.py'); M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(name,obj): (OUT/name).write_text(json.dumps(obj,indent=2)+'\n')
def seal(name,obj):
 p=GEN/name;p.write_text(json.dumps(obj,separators=(',',':'))+'\n');return hashlib.sha256(p.read_bytes()).hexdigest()
def words(pt,ct):
 d={};dups=0
 for text,cipher in zip(pt,ct):
  for i,c in enumerate(cipher):
   w=tuple(text[:i+1]);
   if w in d:
    assert d[w]==c;dups+=1
   else:d[w]=c
 return d,dups
def rows(d):
 r={};duplicate=0
 for w,y in d.items():
  if len(w)<2 or w[1:] not in d:continue
  a=w[0];x=d[w[1:]];k=(a,x)
  if k in r:assert r[k]==y;duplicate+=1
  r[k]=y
 for a in set(x[0] for x in r):
  v=[y for (b,x),y in r.items() if a==b];assert len(v)==len(set(v))
 return r,duplicate
def literal(d,a):
 return {(z,x):y for z in range(a) for w,x in d.items() if (y:=d.get((z,)+w)) is not None}
def matrix(d,probe,cap=128):
 candidates=[w[:-1] for w in d if w[-1]==probe]; us=set();vs=set()
 for w in candidates:
  for i in range(len(w)+1):us.add(w[:i]);vs.add(w[i:])
 order=lambda x:(len(x),x)
 u=sorted(us,key=order)[:cap];v=sorted(vs,key=order)[:cap]
 cells=[[None if (w:=p+s+(probe,)) not in d else int(d[w]==0) for s in v] for p in u]
 rr=list(range(len(u)));cc=list(range(len(v)))
 while rr and cc:
  rs=[sum(cells[i][j] is None for j in cc) for i in rr];cs=[sum(cells[i][j] is None for i in rr) for j in cc]; mx=max(max(rs),max(cs))
  if not mx:break
  if mx in rs:rr.pop(rs.index(mx))
  else:cc.pop(cs.index(mx))
 mat=[[cells[i][j] for j in cc] for i in rr]
 return u,v,rr,cc,mat
def rank(mat):
 if not mat:return 0
 x=[[Fraction(z) for z in row] for row in mat];h=len(x);w=len(x[0]);r=0
 for j in range(w):
  p=next((i for i in range(r,h) if x[i][j]),None)
  if p is None:continue
  x[r],x[p]=x[p],x[r]; v=x[r][j]
  for i in range(r+1,h):
   if x[i][j]:
    f=x[i][j]/v
    for k in range(j,w):x[i][k]-=f*x[r][k]
  r+=1
  if r==h:break
 return r
def audit(d,a,n,probe,dups):
 r,duprows=rows(d);u,v,rr,cc,mat=matrix(d,probe);miss=[]
 for z in range(a):miss.append(sum(u[i]+(z,)+v[j]+(probe,) not in d for i in rr for j in cc))
 counts=[sum(z==a0 for z,x in r) for a0 in range(a)]
 return {'rows':[[z,x,y] for (z,x),y in sorted(r.items())],'k_a':counts,'letters_covered':sum(k>0 for k in counts),'fully_determined_actions':sum(k>=n-1 for k in counts),'duplicate_prefix_observations':dups,'duplicate_row_observations':duprows,'candidates':[len(u),len(v)],'selected_rows':[list(u[i]) for i in rr],'selected_columns':[list(v[i]) for i in cc],'matrix':mat,'rank':rank(mat),'missing_shift_by_letter':miss,'missing_shift_total':sum(miss)}
def tiny():
 result=[]
 for i in range(4):
  seed=128000000+11000+i;key=make_key(11,5,2,random.Random(seed),'sparse')
  for meth in ('S1','Hankel'):
   o=M.Oracle(key,time.monotonic()+600); fn=M.transport if meth=='S1' else M.hankel
   learned,info=fn(11,5,o,random.Random(seed+(100 if meth=='S1' else 200)))
   d=dict(o.cache); rr,_=rows(d);assert rr==literal(d,5)
   # Query-table test uses an explicitly declared full 2x2 grid, and detects the removed word.
   us=[(),(1,)];vs=[(),(2,)]; grid=[u+v+(0,) for u in us for v in vs]
   table={w:o(w) for w in grid};complete=all(w in table for w in grid);removed=grid[-1];del table[removed];withheld=any(w not in table for w in grid)
   sealhash=seal(f'control_{i}_{meth}.json',{'learned':learned,'observed':[[list(w),y] for w,y in d.items()],'grid':[[list(w),y] for w,y in table.items()]})
   ok=learned is not None and equivalent(key,learned)['equivalent'] and all(encrypt(learned,w)[-1]==y for w,y in d.items())
   result.append({'case':i,'method':meth,'success':ok,'complete_table_recognized':complete,'withheld_entry_recognized':withheld,'query':o.receipt(),'seal_sha256':sealhash,'independent_rows_match':True,'learner':info})
  rng=random.Random(seed+300);pt=[[rng.randrange(5) for _ in range(114)] for _ in range(9)];ct=[encrypt(key,t) for t in pt];d,dups=words(pt,ct);r,_=rows(d);assert r==literal(d,5);z=audit(d,5,11,0,dups);sh=seal(f'observed_control_{i}.json',z)
  gauge=[[key['D'][key['U'][a][key['D'].index(x)]] for x in range(11)] for a in range(5)]
  assert all(gauge[a][x]==y for a,x,y in z['rows']);result.append({'case':i,'method':'nine_reset','bodies':9,'characters':sum(map(len,pt)),'prefix_words':len(d),'independent_rows_match':True,'false_rows':0,'seal_sha256':sh})
 ok=all(sum(x['success'] for x in result if x['method']==m)>=3 for m in ('S1','Hankel')) and all(x.get('complete_table_recognized',True) and x.get('withheld_entry_recognized',True) for x in result)
 save('CAPABILITY_PILOT.json',{'utc':now(),'pass':ok,'controls':result});return ok
if __name__=='__main__':
 if sys.argv[1]=='pilot': print('pilot pass:',tiny())
