#!/usr/bin/env python3
"""Serial production writer, independently validated closed export and aggregates."""
import hashlib,json,math,os,statistics,sys
from fractions import Fraction
from pathlib import Path
from measure284 import score
from physical284 import verify
ARMS=('TB3','RA12','RP16','FA16','SR12');THRESH=(18,13,4,69,119,25)
REFS={'flatness':155.4469328140214,'b':110.9041095890411,'bc':92.26900584795321,'T_b':7116.508650519031,'T_bc':6863.093117408906,'EW_b':.08782557042401293,'C6':32.5091324}
MREF=(.06060606060606061,.5151515151515151,.010473108393564188,.4958886780518659)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def value(v):return None if v is None else float(Fraction(*v)) if isinstance(v,list) else v

def pack(q,physical=True):
 if physical:
  n,guards=verify(q);assert n==1027
 else:n=sum(map(len,q['S']));guards=0
 d=score(q['S']);d.update({'id':q['id'],'trial':q['trial'],'language':q['language'],'source_hash':q['source_hash'],'base_key_hash':q['base_key_hash'],'characters':n,'guards':guards});return json.loads(json.dumps(d,allow_nan=False))

def write(rows,path,physical=True):
 # exclusive final publication; an interrupted .part never qualifies as complete
 p=Path(path); tmp=p.with_suffix(p.suffix+'.part')
 with tmp.open('x') as f:
  for q in rows:
   d=pack(q,physical); f.write(json.dumps({'measurement':d,'sha256':digest(d)},sort_keys=True,allow_nan=False)+'\n');f.flush()
  os.fsync(f.fileno())
 if p.exists():raise FileExistsError(p)
 tmp.rename(p)

def validate(path,rows,physical=True):
 lines=Path(path).read_text().splitlines();assert len(lines)==len(rows),'missing/truncated rows'
 expected={(q['trial'],q['id']):q for q in rows};assert len(expected)==len(rows),'duplicate input identity'
 out=[];seen=set()
 for line in lines:
  v=json.loads(line); d=v['measurement'];key=(d['trial'],d['id'])
  assert key not in seen and key in expected,'duplicate/wrong identity';seen.add(key)
  assert v['sha256']==digest(d),'hash mismatch'
  assert d==pack(expected[key],physical),'scientific content differs'
  out.append(d)
 assert seen==set(expected)
 return out

def interval(xs):
 xs=sorted(x for x in xs if x is not None);n=len(xs)
 return [xs[math.ceil(.025*n)-1],xs[math.ceil(.975*n)-1]] if n else None

def aggregate(rows):
 out={}
 for arm in ARMS:
  a=[r for r in rows if r['id']==arm];
  if not a:continue
  stats={}
  for name,ref in REFS.items():
   xs=[value(r['scalar'][name]) for r in a];ci=interval(xs);stats[name]={'median':statistics.median([v for v in xs if v is not None]) if any(v is not None for v in xs) else None,'interval':ci,'contains':ci is not None and ci[0]<=ref<=ci[1]}
  S=[r['lag']['S2'] for r in a];E=[float(Fraction(*r['lag']['E8_rational'])) for r in a if r['lag']['E8_rational']]
  structure=[]
  for key,threshold in zip(('passages','extras','offsets','closures','noncommuting','triangle_agreements'),THRESH):
   def hit(r):
    x=r['structure'][key]
    if key=='closures':return x['status'] in ('EXACT','AT_LEAST') and x['count']>=threshold
    return x>=threshold and (key!='triangle_agreements' or r['structure']['triangle_failures']==0)
   structure.append(sum(hit(r) for r in a))
  marg=[]
  for k,ref in enumerate(MREF):
   xs=[float('inf') if r['marginals155'][k]=='Infinity' else r['marginals155'][k] for r in a];ci=interval(xs)
   marg.append({'interval':ci,'contains':ci is not None and ci[0]<=ref<=ci[1]})
  n=len(a);floor=math.ceil(.1*n); valid=all(x>=floor for x in structure); eci=interval(E);sci=interval(S)
  historical=eci is not None and eci[0]<=15/66<=eci[1];current=eci is not None and eci[0]<=.227<=eci[1]
  common=all(stats[k]['contains'] for k in ('flatness','b','bc','T_b','T_bc','EW_b')) and sci[0]<=66<=sci[1] and valid and all(r['doubles']==0 for r in a)
  out[arm]={'n':n,'scalars':stats,'S2_median':statistics.median(S),'S2_interval':sci,'E8_median':statistics.median(E) if E else None,'E8_interval':eci,'six_floor_counts':structure,'marginals155':marg,'card_v3':common and historical,'cohort_v5':common and current and all(v['contains'] for v in marg),'doubles':sum(r['doubles'] for r in a),'onset_count':sum(r['onset'] for r in a),'any13_count':sum(r['lag']['any13'] for r in a),'max_run':max(r['lag']['Lmax'] for r in a),'pooled_bins':[[sum(r['lag']['bins'][j][0] for r in a),sum(r['lag']['bins'][j][1] for r in a)] for j in range(5)]}
 if 'TB3' in out:
  for arm in ARMS[1:]:
   if arm in out:
    a=out[arm];a['advance']=all(x>=math.ceil(.1*a['n']) for x in a['six_floor_counts']) and a['doubles']==0 and a['scalars']['b']['contains'] and a['scalars']['C6']['contains'] and a['S2_interval'][0]<=66<=a['S2_interval'][1] and a['E8_median'] is not None and a['E8_median']<out['TB3']['E8_median']
 return out

def fixtures():
 rows=[]
 for i in range(16):
  for j,arm in enumerate(ARMS):
   bodies=[[(t+i+j+k)%7 for t in range(12+k)] for k in range(9)]
   rows.append({'id':arm,'trial':284000000+i,'language':'en' if i%2==0 else 'fi','source_hash':str(i),'base_key_hash':str(i),'S':bodies})
 return rows

def rehearsal(path):
 rows=fixtures();p=Path(path);write(rows,p,False); measured=validate(p,rows,False);assert len(measured)==80 and len(aggregate(measured))==5
 original=p.read_text(); lines=original.splitlines()
 for kind in ('missing','duplicate','truncated','identity','scientific','interrupted'):
  z=lines.copy()
  if kind=='missing':z.pop()
  if kind=='duplicate':z[-1]=z[0]
  if kind=='truncated':z[-1]=z[-1][:-5]
  if kind in ('identity','scientific'):
   a=json.loads(z[-1]);d=a['measurement'];d['id']='WRONG' if kind=='identity' else d['id']
   if kind=='scientific':d['lag']['S2']+=1
   a['sha256']=digest(d);z[-1]=json.dumps(a)
  if kind=='interrupted':z=z[:20]
  tmp=p.with_name('negative_'+kind+'.jsonl');tmp.write_text('\n'.join(z)+'\n')
  try:validate(tmp,rows,False)
  except (AssertionError,ValueError,KeyError):pass
  else:raise AssertionError('not detected '+kind)
 print('PASS 80 distinct rows, 5 arms, aggregate, missing/duplicate/truncated/identity/rehashed-content/interrupted-file detection')
if __name__=='__main__':rehearsal(sys.argv[1])

def compare(a,b,path='$',diff=None):
 """Recursive schema comparison; nonzero float differences are always recorded."""
 if diff is None:diff=[]
 if isinstance(a,dict) and isinstance(b,dict):
  for k in sorted(a.keys()|b.keys()):
   if k not in a or k not in b:diff.append({'path':path+'.'+k,'failure':'missing key'})
   else:compare(a[k],b[k],path+'.'+k,diff)
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):diff.append({'path':path,'failure':'length','left':len(a),'right':len(b)})
  for i,(x,y) in enumerate(zip(a,b)):compare(x,y,path+f'[{i}]',diff)
 elif isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):
  if a!=b:
   delta=abs(a-b);tol=1e-8+1e-10*abs(b);diff.append({'path':path,'left':a,'right':b,'difference':delta,'failure':isinstance(a,int) and isinstance(b,int) or delta>tol})
 elif a!=b:diff.append({'path':path,'left':a,'right':b,'failure':True})
 return diff
