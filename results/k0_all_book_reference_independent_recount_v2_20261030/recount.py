#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 540 independent finite physical and cohort recount; derived from step 529; one worker."""
import collections, hashlib, itertools, json, math, os, random, statistics, sys, time
from pathlib import Path
import numpy as np
from scipy.stats import beta
P=Path(__file__).resolve().parent
PROD=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030')
RAW=PROD/'generated/main/raw.jsonl'
HASH='98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5'
BOOKS=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
WINDOWS={'S2':[50,85], 'S2_reference':[45,95], 'E8':[.33,.60], 'E8_calibrated':[.3344155844155844,.5120736237757514]}
SEED=540009000

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def expected():
 nexts=[515100000+(i-515100000)%9 for i in range(9)]; out=[]
 for c in range(48):
  for s in range(4):
   for r in ((4*c+s)%3,3+(4*c+s)%6):
    out.append((nexts[r],c,BOOKS[r], 'en' if r<3 else 'fi')); nexts[r]+=9
 return out

def identity(rows):
 e=expected(); assert len(rows)==384
 for row,(trial,c,b,lang) in zip(rows,e):
  assert (row['trial'],row['cohort'],row['book']['id'],row['language'],row['book']['language'])==(trial,c,b,lang,lang)
 assert len({r['trial'] for r in rows})==384
 assert collections.Counter(r['book']['id'] for r in rows)==dict(zip(BOOKS,[64]*3+[32]*6))

def physical(r):
 k=r['key']; n=83; a=len(k['read']); assert k['id']=='K0' and k['H']==0
 perm=lambda x: sorted(x)==list(range(n))
 assert perm(k['deck']) and perm(k['S']) and len(set(k['read']))==a and all(0<=x<n for x in k['read'])
 assert k['trial']==r['trial'] and k['m']==16 and k['guard_universally_inactive'] is True
 assert sorted(k['regionF']+k['regionN'])==list(range(n)) and len(k['regionF'])==41 and set(k['read'])<=set(k['regionF'])
 assert len(set(k['favorites']))==41 and {k['deck'][p] for p in k['regionF']}==set(k['favorites'])
 assert len(k['actions'])==len(k['core_pairs'])==len(k['tapes'])==len(k['pairs'])==len(k['core_attempts'])==a
 assert k['tapes']==k['core_pairs'] and len(k['attempts'])==a
 assert all(len(ps)==16 and all(len(z)==2 and 0<=z[0]<n and 0<=z[1]<n and z[0]!=z[1] for z in ps) for ps in k['pairs'])
 assert all(v>0 for v in k['attempts'])
 cross=k['shuffleCross']; assert len({x for pair in cross for x in pair})==2*len(cross)
 assert all(x in k['regionF'] and y in k['regionN'] for x,y in cross)
 pre=k['S'][:]
 for x,y in reversed(cross): pre[x],pre[y]=pre[y],pre[x]
 assert {pre[x] for x in k['regionF']}==set(k['regionF']) and {pre[x] for x in k['regionN']}==set(k['regionN'])
 for letter,(action,pairs) in enumerate(zip(k['actions'],k['core_pairs'])):
  assert len(pairs)==8 and all(len(z)==2 and 0<=z[0]<n and 0<=z[1]<n and z[0]!=z[1] for z in pairs)
  assert k['core_attempts'][letter]>0 and all(action[p]!=k['read'][letter] for p in k['read'])
  pull=list(range(n))
  for x,y in pairs: pull[x],pull[y]=pull[y],pull[x]
  assert action==[k['S'][p] for p in pull] and perm(action)
 def run(seq,decode):
  deck=k['deck'][:]; last=-1; out=[]
  for v in seq:
   faces=[deck[p] for p in k['read']]
   guard=last in faces
   if guard:
    faces[faces.index(last)]=deck[next(i for i in range(n) if i not in k['read'])]
   assert not guard and len(set(faces))==a and last not in faces
   letter=faces.index(v) if decode else v
   assert 0<=letter<a
   c=faces[letter]; out.append(letter if decode else c)
   deck=[deck[p] for p in k['actions'][letter]]; last=c
  return out
 assert len(r['pt'])==len(r['S'])==9
 for pt,ct in zip(r['pt'],r['S']):
  assert run(pt,False)==ct and run(ct,True)==pt
  assert all(x!=y for x,y in zip(ct,ct[1:]))
 return sum(map(len,r['S']))

def lag_a(S):
 hit=[0]*64; opp=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]; d=0
   while d<min(len(a),len(b)) and a[d]==b[d]: d+=1
   if d==0 or d==min(len(a),len(b)):continue
   for z in range(1,65):
    if d+z<len(a) and d+z<len(b):
     opp[z-1]+=1; hit[z-1]+=a[d+z]==b[d+z]
 return hit,opp

def lag_b(S):
 hit=[0]*64;opp=[0]*64
 for a,b in itertools.combinations(S,2):
  mismatch=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
  if not mismatch:continue
  for p,(x,y) in enumerate(zip(a[mismatch+1:mismatch+65],b[mismatch+1:mismatch+65])):
   opp[p]+=1; hit[p]+=int(x==y)
 return hit,opp

def values(h):
 s=sum(h[:32]); return s, sum(h[:8])/s if s else None

def nr(x,p):
 x=sorted(x); return x[max(0,math.ceil(p*len(x))-1)] if x else None

def interval(k,n):
 return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]

def ecdf(xs):
 c=collections.Counter(x for x in xs if x is not None); n=sum(c.values()); total=0; out=[]
 for v in sorted(c):
  total+=c[v];out.append([v,c[v],total,total/n])
 return out

def aggregate(rows,bootstrap=True):
 identity(rows); groups=[]
 for size in (8,16):
  items=[]
  for start in range(0,384,size):
   block=rows[start:start+size]; ss=[r['S2'] for r in block]; ee=[r['E8'] for r in block]
   items.append({'S2':statistics.median(ss),'E8':statistics.median(ee) if all(x is not None for x in ee) else None})
  bands={k:[nr([z[k] for z in items if z[k] is not None],p) for p in (.025,.5,.975)] for k in ('S2','E8')}
  misses={}
  for name,(lo,hi) in WINDOWS.items():
   k='S2' if name.startswith('S2') else 'E8'; vals=[z[k] for z in items if z[k] is not None]; m=sum(not lo<=v<=hi for v in vals)
   misses[name]={'misses':m,'denominator':len(vals),'undefined':len(items)-len(vals),'interval':interval(m,len(vals)) if vals else None}
  groups.append({'size':size,'items':items,'bands':bands,'ecdf':{k:ecdf([z[k] for z in items]) for k in ('S2','E8')},'misses':misses})
 out={'cohorts':groups}
 for key,selector in [('language',lambda r:r['language']),('book',lambda r:str(r['book']['id']))]:
  categories=sorted(set(selector(r) for r in rows)); out[key]={}
  for category in categories:
   subset=[r for r in rows if selector(r)==category]
   out[key][category]={'n':len(subset),'bands':{k:[nr([r[k] for r in subset if r[k] is not None],p) for p in (.025,.5,.975)] for k in ('S2','E8')},'ecdf':{k:ecdf([r[k] for r in subset]) for k in ('S2','E8')}}
 if bootstrap:
  rng=np.random.default_rng(SEED); samples={str(size):{k:[] for k in ('S2_low','S2_med','S2_high','E8_low','E8_med','E8_high',*WINDOWS)} for size in (8,16)}
  for _ in range(4000):
   pick=rng.integers(0,24,24)
   for idx,size in enumerate((8,16)):
    base=groups[idx]['items']; sample=[base[2*b+j] for b in pick for j in range(2)] if size==8 else [base[b] for b in pick]
    d=samples[str(size)]
    for k in ('S2','E8'):
     vals=[v[k] for v in sample if v[k] is not None]
     for suffix,p in zip(('low','med','high'),(.025,.5,.975)):d[k+'_'+suffix].append(nr(vals,p))
    for name,(lo,hi) in WINDOWS.items():
     k='S2' if name.startswith('S2') else 'E8'; vals=[v[k] for v in sample if v[k] is not None]
     d[name].append(sum(not lo<=v<=hi for v in vals)/len(vals) if vals else None)
  out['bootstrap']={size:{k:[nr([x for x in vals if x is not None],p) for p in (.025,.975)] for k,vals in ds.items()} for size,ds in samples.items()}
  out['bootstrap_undefined']={size:{k:sum(x is None for x in vals) for k,vals in ds.items()} for size,ds in samples.items()}
 return out

def fixture(shift):
 rows=[]
 for i,(t,c,b,l) in enumerate(expected()):
  s=120 if shift and c>=24 else 60
  rows.append({'trial':t,'cohort':c,'book':{'id':b,'language':l,'start':0},'language':l,'S2':s,'E8':.7 if shift and c>=24 else .4})
 return rows

def render(x):
 lines=[]
 for g in x['cohorts']:
  lines.append('size %s bands %s misses %s' % (g['size'],json.dumps(g['bands'],sort_keys=True),json.dumps(g['misses'],sort_keys=True)))
 lines.append('bootstrap '+json.dumps(x.get('bootstrap',{}),sort_keys=True))
 return '\n'.join(lines)+'\n'

def compare(expected,actual,prose):
 assert expected==actual
 assert render(expected)==prose

def floor_joint(vals,status,conflict):
 floors=[18,13,4,69,119,25]
 return all(v>=f and not (i==3 and status=='UNKNOWN') and not (i==5 and conflict) for i,(v,f) in enumerate(zip(vals,floors)))

def controls(dest):
 t=time.monotonic(); rows=fixture(True); save(dest/'fixture.json',rows); rows=json.loads((dest/'fixture.json').read_text()); x=aggregate(rows)
 assert x['cohorts'][0]['misses']['S2']['misses']==24 and x['cohorts'][1]['misses']['S2']['misses']==12
 assert x['cohorts'][0]['misses']['E8']['misses']==24 and x['cohorts'][1]['misses']['E8']['misses']==12
 assert aggregate(fixture(False),False)['cohorts'][0]['misses']['S2']['misses']==0
 assert floor_joint([18,13,4,69,119,25],'AT_LEAST',0)
 assert not floor_joint([18,13,4,69,119,25],'UNKNOWN',0)
 assert not floor_joint([18,13,4,69,119,25],'EXACT',1)
 save(dest/'fixture_result.json',x); (dest/'fixture_prose.txt').write_text(render(x))
 actual=json.loads((dest/'fixture_result.json').read_text()); compare(x,actual,(dest/'fixture_prose.txt').read_text())
 for fault in ('count','quantile','bootstrap','prose'):
  bad=json.loads(json.dumps(actual)); prose=render(actual)
  if fault=='count':bad['cohorts'][0]['misses']['S2']['misses']+=1
  if fault=='quantile':bad['cohorts'][0]['bands']['S2'][0]+=1
  if fault=='bootstrap':bad['bootstrap']['8']['S2_low'][0]+=1
  if fault=='prose':prose+='fault\n'
  save(dest/'fault.json',bad); sha(dest/'fault.json')
  try:compare(x,json.loads((dest/'fault.json').read_text()),prose);raise RuntimeError(fault+' accepted')
  except AssertionError:pass
 rebuild=dest/'empty_rebuild';rebuild.mkdir(exist_ok=False)
 rebuilt=aggregate(json.loads((dest/'fixture.json').read_text()));save(rebuild/'result.json',rebuilt)
 (rebuild/'prose.txt').write_text(render(rebuilt));compare(x,json.loads((rebuild/'result.json').read_text()),(rebuild/'prose.txt').read_text())
 for op in ('missing','duplicate','swap','quota'):
  r=fixture(False)
  if op=='missing':r.pop()
  if op=='duplicate':r[1]=r[0].copy()
  if op=='swap':r[0],r[2]=r[2],r[0]
  if op=='quota':r[0]['book']['id']=1342
  try:identity(r);raise RuntimeError(op+' accepted')
  except AssertionError:pass
 h=[0]*64
 for lag in (8,9,32,33,64):h[lag-1]=1
 assert values(h)==(3,1/3) and values([0]*64)==(0,None)
 assert nr([1,1,2,3],.5)==1 and statistics.median([0]*7+[100]+[10]*8)==10 and statistics.median([statistics.median([0]*7+[100]),statistics.median([10]*8)])==5
 # literal enumeration checks paired-block bootstrap combinatorics
 pairs=[(0,2),(1,4)]; literal=[statistics.median([x for i in seq for x in pairs[i]]) for seq in itertools.product(range(2),repeat=2)]
 assert literal==[1.,1.5,1.5,2.5]
 a=[[0,1,2,3,4,5,6,7,8],[0,1,9,3,4,5,6,7,8]]; assert lag_a(a)==lag_b(a)
 out={'status':'PASS','elapsed_seconds':time.monotonic()-t,'checks':['384 disk fixture shifted and unshifted','nested book.id and fixed quotas','missing duplicate same-set swap wrong quota','lags 8 9 32 33 64 zero denominator','ties and union median trap','literal paired-block finite resampling','two lag counters','UNKNOWN and triangle conflict','rehashed semantic and prose faults','empty fixture rebuild']};save(dest/'controls.json',out);return out

def main():
 mode=sys.argv[1]; dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True); start=time.monotonic()
 if mode=='controls':print(controls(dest));return
 assert sha(RAW)==HASH
 jobs=json.loads((PROD/'JOBS.json').read_text()); assert sha(PROD/'JOBS.json')=='98c95129523f70d05fde9688565841a63bd02a6957ec19eeef104802699ec8ba'
 rows=[]; count=0
 with RAW.open() as f:
  for ix,line in enumerate(f):
   if mode=='pilot' and ix>=16:break
   r=json.loads(line); assert (r['trial'],r['cohort'])==(jobs[ix]['trial'],jobs[ix]['cohort'])
   count+=physical(r); h,o=lag_a(r['S']);assert (h,o)==lag_b(r['S']);s,e=values(h)
   rows.append({k:r[k] for k in ('trial','cohort','book','language')}|{'hits':h,'opportunities':o,'S2':s,'E8':e})
 if mode=='pilot':
  assert len(rows)==16;save(dest/'pilot.json',{'rows':16,'characters':count,'seconds':time.monotonic()-start,'raw_hash':HASH});print('pilot',count,time.monotonic()-start);return
 assert len(rows)==384;identity(rows);save(dest/'rows.json',rows); result=aggregate(rows); save(dest/'result.json',result); (dest/'numerical.txt').write_text(render(result))
 save(dest/'seal.json',{'rows_sha256':sha(dest/'rows.json'),'result_sha256':sha(dest/'result.json'),'raw_sha256':HASH,'characters':count,'elapsed_seconds':time.monotonic()-start})
 print('sealed',count,time.monotonic()-start)
if __name__=='__main__':main()
