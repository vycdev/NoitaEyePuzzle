#!/Users/vycdev/eyeloop/venv/bin/python
"""Frozen step-350 synthetic generator, disk finalizer and analysis."""
import os,sys,json,hashlib,datetime,time,subprocess,math,statistics,itertools,csv,importlib.util
from pathlib import Path
from fractions import Fraction
from collections import Counter
import source350,physical350,returns350,floors350,null350
O=Path(__file__).resolve().parent;ROOT=O.parents[1];G=O/'generated';START=datetime.datetime.fromisoformat('2026-10-29T22:53:50+00:00')
FAMILIES=('contiguous','unigram','markov');ARMS=('LF4','K0');BOOK_CACHE={}
# The exact named data closure, current task-owned code/output, and explicit runtime roots.
pins=json.loads((O/'INPUTS.json').read_text())['paths'];DATA=set(str(Path(x['path']).resolve()) for x in pins)
DATA.update(str((O.parent/'lf4_fresh_source_generalization_20261029'/name).resolve()) for name in ('card_counter.py','detector_audit.py','counts.py'))
LIBROOTS=('/Users/vycdev/eyeloop/venv/','/opt/homebrew/','/usr/','/System/','/Library/Apple/','/nix/store/')
def guard(event,args):
 if event!='open' or not args:return
 p=args[0]
 if not isinstance(p,(str,bytes,os.PathLike)):return
 path=str(Path(os.fsdecode(p)).resolve());mode=args[1] if len(args)>1 else 'r';flags=args[2] if len(args)>2 else 0
 writing=(isinstance(mode,str) and any(x in mode for x in 'wax+')) or (isinstance(flags,int) and flags & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC))
 if writing:
  if not path.startswith(str(O)+os.sep):raise PermissionError('write outside owned tree '+path)
 elif path not in DATA and not path.startswith(str(O)+os.sep) and not any(path.startswith(x) for x in LIBROOTS):raise PermissionError('undeclared read '+path)
sys.addaudithook(guard)
spec=importlib.util.spec_from_file_location('scalar_shared',O.parent/'lf4_fresh_source_generalization_20261029/card_counter.py');scalar=importlib.util.module_from_spec(spec);spec.loader.exec_module(scalar)
def clock(stage,reserve=1200):
 now=datetime.datetime.now(datetime.timezone.utc);spent=(now-START).total_seconds();entry={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':spent};print(json.dumps(entry),flush=True)
 with (G/'clock.jsonl').open('a') as f:f.write(json.dumps(entry)+'\n')
 if spent+reserve>=10800:raise TimeoutError('original awake deadline and delivery reserve')
def canon(x):return json.dumps(json.loads(json.dumps(x,allow_nan=False)),sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(x):return hashlib.sha256(canon(x)).hexdigest()
def filehash(p):
 b=Path(p).read_bytes();return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def dump(p,obj):Path(p).write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def ids(family,start,n):
 i=FAMILIES.index(family);return [(start+1000*i+2*k+j,('en','fi')[j],([0,1,2] if j==0 else [3,4,5,6,7,8])[k%(3 if j==0 else 6)]) for k in range(n//2) for j in range(2)]
def getbook(i):
 if i not in BOOK_CACHE:BOOK_CACHE[i]=source350.book(i)
 return BOOK_CACHE[i]
def node(script,args=(),payload=None):
 env={**os.environ,'NOITA_DATA_ROOT':str(ROOT),'UV_THREADPOOL_SIZE':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1','TMPDIR':str(G),'XDG_CACHE_HOME':str(G),'PYTHONDONTWRITEBYTECODE':'1'}
 r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/script),*map(str,args)],input=json.dumps(payload) if payload is not None else None,text=True,capture_output=True,check=True,env=env,timeout=300)
 return json.loads(r.stdout)
def key(trial,A):return node('key350.cjs',(trial,A))
def detect(packets):return node('detector350.cjs',payload=packets)
def group(family,trial,language,index):
 b=getbook(index);assert b['language']==language
 pt=source350.make(family,trial,b);k=key(trial,len(b['alphabet']));arms={}
 for arm in ARMS:
  S=[]
  for p in pt:
   c=physical350.pull(k,p,arm)
   if physical350.locations(k,p,arm)!=c or physical350.locations(k,c,arm,True)!=p or physical350.pull(k,c,arm,True)!=p:raise ValueError('physical replay')
   if any(a==b for a,b in zip(c,c[1:])):raise ValueError('double')
   S.append(c)
  if [null350.lcp(S[i],S[j]) for i in range(9) for j in range(i+1,9)]!=source350.P:raise ValueError('prefix tree')
  arms[arm]=S
 return {'trial':trial,'family':family,'language':language,'book':b['book'],'pt':pt,'key':k,'arms':arms}
def metrics(S,H):
 r=returns350.measure(S);st=floors350.evaluate(S,H);sc=scalar.scalar_count(S,H)
 # Independent integer/ratio audit of the canonical card's b and C6.
 openlen=(24,24,24,5,9,5,20,20,20);counts=[Counter(s[n:]) for s,n in zip(S,openlen)];ns=[len(s)-n for s,n in zip(S,openlen)];N=sum(ns);total=sum(counts,Counter())
 b=Fraction(83*sum(x*x for x in total.values())-N*N,N)
 cross=sum(2*(83*counts[i][x]-ns[i])*(83*counts[j][x]-ns[j]) for i in range(9) for j in range(i+1,9) for x in range(83));C=Fraction(cross,83*N)
 if abs(float(b)-sc['b'])>1e-9 or abs(float(C)-sc['C6'])>1e-9:raise ValueError('independent scalar audit')
 return {'returns':r,'structure':st,'card':sc}
def envelope(row):return {'row':row,'sha256':digest(row)}
def write_jsonl(path,rows):
 with Path(path).open('x') as f:
  for r in rows:f.write(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def finalize(groups,path,include_null=True):
 originals=[]
 for g in groups:
  for arm in ARMS:
   row={'trial':g['trial'],'family':g['family'],'language':g['language'],'book':g['book'],'arm':arm,'null':False,'S':g['arms'][arm]}
   if 'carrier' in g:row['carrier']=g['carrier'][arm]
   originals.append(row)
 H=detect([x['S'] for x in originals]);records=[];nulls=[]
 for row,h in zip(originals,H):
  row['H']=h;row['measurement']=metrics(row['S'],h)
  if 'carrier' in row:row['measurement']['structure']={**row['carrier'],**floors350.classify(row['carrier'])}
  records.append(row)
  if not include_null:continue
  S,info=null350.generate(row['S'],h,row['trial'],row['arm']);nulls.append({k:row[k] for k in ('trial','family','language','book','arm') } | {'null':True,'S':S,'null_info':info})
 for row,h in zip(nulls,detect([x['S'] for x in nulls]) if nulls else []):
  row['H']=h;row['measurement']=metrics(row['S'],h);records.append(row)
 write_jsonl(path,[envelope(r) for r in records]);return len(records)
def validate(path,expected,family,allow_carriers=False):
 records=[json.loads(s) for s in Path(path).read_text().splitlines() if s.strip()];seen={}
 for e in records:
  q=e['row'];k=(q['trial'],q['arm'],q['null'])
  if k in seen or e['sha256']!=digest(q):raise ValueError('duplicate or row hash')
  if q['family']!=family or len(q['S'])!=9 or any(len(s)!=n for s,n in zip(q['S'],source350.L)) or any(type(v)!=int or v<0 or v>=83 for s in q['S'] for v in s):raise ValueError('family or packet shape')
  seen[k]=q
 if set(seen)!=set(expected):raise ValueError('missing or unexpected row')
 for e,h in zip(records,detect([e['row']['S'] for e in records])):
  q=e['row']
  expected_metrics=metrics(q['S'],h)
  if 'carrier' in q:
   if not allow_carriers or q['null']:raise ValueError('artificial carrier outside fixtures')
   expected_metrics['structure']={**q['carrier'],**floors350.classify(q['carrier'])}
  if q['H']!=h or canon(q['measurement'])!=canon(expected_metrics):raise ValueError('rehash semantic mismatch')
  if q['null']:
   base=seen[(q['trial'],q['arm'],False)];null350.audit(base['S'],q['S'],base['H'],q['null_info']['permutation'])
 return list(seen.values())
def signs(rows,arms=('LF4','K0')):
 orig={(r['trial'],r['arm']):r for r in rows if not r['null']};f=u=t=m=0
 for trial in sorted({i for i,a in orig}):
  x=orig[trial,arms[0]]['measurement']['returns']['E8'];y=orig[trial,arms[1]]['measurement']['returns']['E8']
  if x is None or y is None:m+=1
  else:
   x=Fraction(*x);y=Fraction(*y);f+=x<y;u+=x>y;t+=x==y
 n=f+u;num=sum(math.comb(n,k) for k in range(f,n+1));return {'decreases':f,'increases':u,'ties':t,'missing':m,'n':n,'p_numerator':num,'p_denominator':2**n,'p':num/2**n,'attainable_floor':2**-n}
def power(s):
 # Exact rational multinomial projection, with tied/missing categories pooled.
 den=sum(s[k] for k in ('decreases','increases','ties','missing'));n=s['decreases']+s['increases']
 if not n:return 0.
 q=Fraction(n,den);a=Fraction(s['decreases'],n);result=Fraction(0)
 for non in range(33):
  for k in range(non+1):
   if sum(math.comb(non,j) for j in range(k,non+1))*300 < 2**non:
    result+=math.comb(32,non)*q**non*(1-q)**(32-non)*math.comb(non,k)*a**k*(1-a)**(non-k)
 return float(result)
def dist(vals):
 vals=[v for v in vals if v is not None];v=sorted(math.inf if x=='+inf' else x for x in vals)
 if not v:return {'n':0,'median':None,'central95':None}
 safe=lambda x:'+inf' if x==math.inf else x
 return {'n':len(v),'median':safe(statistics.median(v)),'central95':[safe(v[max(0,math.ceil(.025*len(v))-1)]),safe(v[max(0,math.ceil(.975*len(v))-1)])]}
def aggregate(rows):
 out={}
 for arm,isnull,language in itertools.product(ARMS,(False,True),('pooled','en','fi')):
  v=[q for q in rows if q['arm']==arm and q['null']==isnull and (language=='pooled' or q['language']==language)]
  if not v:continue
  rr=[q['measurement']['returns'] for q in v];ss=[q['measurement']['structure'] for q in v];cc=[q['measurement']['card'] for q in v]
  zero_runs=sum(any(int(k)>=13 and n for k,n in r['full_histogram'].items()) for r in rr);zero_masks=sum(r['d24_masks']>0 for r in rr)
  out[f'{arm}/{"null" if isnull else "original"}/{language}']={'n':len(v),'six_floors':{k:sum(s['hits'][k] for s in ss) for k in floors350.LIMIT},'joint':sum(s['joint'] for s in ss),'doubles':sum(c['doubles'] for c in cc),'S2':dist([r['S2'] for r in rr]),'E8':dist([float(Fraction(*r['E8'])) if r['E8'] else None for r in rr]),'marginals155':[dist([r['marginals155'][i] for r in rr]) for i in range(4)],'card':{k:dist([c[k] for c in cc]) for k in ('flatness','b','bc','T_b','T_bc','EW_b','C6')},'Lmax':dist([r['Lmax'] for r in rr]),'N4':sum(r['N4'] for r in rr),'N8':sum(r['N8'] for r in rr),'RF':dist([r['RF'] for r in rr]),'groups_with_full_suffix13':zero_runs,'full_suffix13':sum(sum(n for k,n in r['full_histogram'].items() if int(k)>=13) for r in rr),'d24_opportunities':sum(r['d24_opportunities'] for r in rr),'d24_masks':sum(r['d24_masks'] for r in rr),'groups_with_mask':zero_masks,'zero_group_upper95':1-.05**(1/len(v)) if zero_runs==0 else None,'zero_mask_group_upper95':1-.05**(1/len(v)) if zero_masks==0 else None,'books':dict(Counter(str(q['book']) for q in v))}
 return out
def stage(family,start,n,tag,dest):
 t=time.monotonic();expect=ids(family,start,n);groups=[group(family,trial,lang,book) for trial,lang,book in expect]
 raw=dest/(tag+'_raw.jsonl');closed=dest/(tag+'_closed.jsonl');write_jsonl(raw,groups);finalize(groups,closed)
 expected=[(trial,arm,control) for trial,_,_ in expect for arm in ARMS for control in (False,True)]
 rows=validate(closed,expected,family);allow={trial:(lang,source350.BOOKS[book][1]) for trial,lang,book in expect}
 if any((r['language'],r['book'])!=allow[r['trial']] for r in rows):raise ValueError('book allocation')
 return rows,{'raw':filehash(raw),'closed':filehash(closed),'seconds':time.monotonic()-t,'groups':n,'records':len(rows)}
def holm(ps):
 order=sorted(ps,key=ps.get);out={};m=0
 for i,k in enumerate(order):m=max(m,min(1,(len(ps)-i)*ps[k]));out[k]=m
 return out
