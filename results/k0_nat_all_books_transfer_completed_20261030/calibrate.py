import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import collections,hashlib,importlib.util,itertools,json,math,statistics,subprocess,sys,time
import report
from pathlib import Path
from scipy.stats import beta
P=Path(__file__).resolve().parent; F=P/'generated/factory'; G=P/'generated';sys.dont_write_bytecode=True

def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
C=load('cnt',F/'results/canonical_saved_card_census_20261029/counters.py')
GRAPH=load('graph',F/'results/threshold_neighbourhood_census_20261030/graph.py')
I=load('physical',F/'results/threshold_neighbourhood_census_20261030/instrument.py')
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js_hash(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def count1(S):
 hits=[0]*64;opp=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j];d=lcp(a,b)
   if not 0<d<min(len(a),len(b)):continue
   for k in range(1,65):
    if d+k>=min(len(a),len(b)):break
    opp[k-1]+=1;hits[k-1]+=int(a[d+k]==b[d+k])
 return hits,opp
def count2(S):
 pairs=[(a,b,lcp(a,b)) for a,b in itertools.combinations(S,2)]
 hs=[];op=[]
 for k in range(1,65):
  avail=[(a,b,d) for a,b,d in pairs if 0<d and d+k<min(len(a),len(b))]
  op.append(len(avail));hs.append(sum(a[d+k]==b[d+k] for a,b,d in avail))
 return hs,op
def flags(v):
 hits={}
 for n,t in zip(GRAPH.NAMES,GRAPH.BASE):
  hits[n]=None if n=='closures' and (v['closure_status']=='UNKNOWN' or (v['closure_status']=='AT_LEAST' and v[n]<t)) else v[n]>=t and (n!='triangle_agreements' or v['triangle_failures']==0)
 return hits,False if False in hits.values() else None if None in hits.values() else True
def score(q):
 S=q['S']; H=q['H']; key=q['key']; pt=q['pt'];t=q['trial']
 assert q['language']==('en' if t%9<3 else 'fi')
 books=json.loads((P/'BOOKS.json').read_text()); book=books[t%9]
 assert q['book']['id']==book['book'] and q['book']['language']==book['language'] and isinstance(q['book']['start'],int) and 0<=q['book']['start']<book['bytes']
 assert q['source_hash']==js_hash(pt) and q['key_hash']==js_hash(key)
 assert tuple(map(len,S))==tuple(map(len,pt))==C.LENGTHS and sum(map(len,S))==1027
 assert tuple(lcp(a,b) for a,b in itertools.combinations(S,2))==C.PREFIX
 assert tuple(lcp(a,b) for a,b in itertools.combinations(pt,2))==C.PREFIX
 for h in H:
  i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];n=h['length'];assert 0<=i<j<9 and 0<=a<a+n<=len(S[i]) and 0<=b<b+n<=len(S[j]);assert h['end']==a+n and h['other_end']==b+n and h['offset']==b-a
  x,y=S[i][a:a+n],S[j][b:b+n];m=dict(zip(x,y));assert len(m)==len(set(m.values())) and sorted(map(list,m.items()))==h['arrows'] and n>=24 and n-len(m)>=3 and 4*sum(u==v for u,v in zip(x,y))<=n
 for a in range(len(key['read'])):assert all(key['actions'][a][p]!=key['read'][a] for p in key['read'])
 for a,b in zip(pt,S):
  assert all(x!=y for x,y in zip(b,b[1:]));d,g=I.scatter(key,b,mode='K0',decode=True);e,h=I.scatter(key,a,mode='K0');assert d==a and e==b and g==h==0
 x,y=count1(S);assert (x,y)==count2(S);z=C.lag_count(S);assert x==z['lag_counts'] and y==z['opportunities'];s=sum(x[:32]);e=sum(x[:8])/s if s else None
 v=GRAPH.count(S,H,cap=70);assert v['closure_status'] in ('EXACT','AT_LEAST','UNKNOWN');assert v['closures']<=70
 if v['closure_status']=='AT_LEAST':assert v['closures']==70
 if v['closure_status']=='EXACT':assert v['closures']<70
 hits,joint=flags(v);assert (hits,joint)==GRAPH.reduce(v,GRAPH.BASE)
 return dict(trial=t,cohort=q['cohort'],language=q['language'],book=q['book'],S2=s,E8=e,lag_counts=x,opportunities=y,hits=hits,joint=joint,graph={k:v[k] for k in GRAPH.NAMES+('closure_status','triangle_failures')})
def cohort(rows,n):
 assert len(rows)==n and len({x['trial'] for x in rows})==n and sum(x['language']=='en' for x in rows)==n//2
 assert all(x['language']==('en' if x['trial']%9<3 else 'fi') for x in rows)
 e=[x['E8'] for x in rows if x['E8'] is not None]
 return dict(S2=statistics.median(x['S2'] for x in rows),E8=statistics.median(e) if len(e)==n else None,E8_conditional=statistics.median(e) if e else None,E8_missing=n-len(e),joint=sum(x['joint'] is True for x in rows),unknown=sum(x['joint'] is None for x in rows),n=n)
def quant(xs):
 a=sorted(x for x in xs if x is not None);n=len(a)
 return dict(n=n,missing=len(xs)-n,nearest_rank=[a[math.ceil(p*n)-1] for p in (.025,.5,.975)] if n else [None]*3,ecdf=[{'value':v,'count':a.count(v),'cum':sum(x<=v for x in a),'n':n} for v in sorted(set(a))])
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def summarize(rows):
 jobs=json.loads((P/'JOBS.json').read_text()); assert len(rows)==len(jobs)==384
 books=json.loads((P/'BOOKS.json').read_text())
 for r in rows:
  b=books[r['trial']%9]; assert r['book']['id']==b['book'] and r['book']['language']==b['language']==r['language'] and isinstance(r['book']['start'],int) and 0<=r['book']['start']<b['bytes']
  assert r['S2']==sum(r['lag_counts'][:32]) and r['E8']==(sum(r['lag_counts'][:8])/r['S2'] if r['S2'] else None)
 assert [(r['trial'],r['cohort']) for r in rows]==[(j['trial'],j['cohort']) for j in jobs]
 cs=[cohort(rows[i:i+8],8) for i in range(0,384,8)];ds=[cohort(rows[i:i+16],16) for i in range(0,384,16)]
 tables={}
 for label,groups in [('8',cs),('16',ds)]:
  bands={k:quant([x[k] for x in groups]) for k in ('S2','E8','E8_conditional')}; windows={}
  for name,key,lo,hi in [('S2_50_85','S2',50,85),('E8_033_060','E8',.33,.60),('S2_45_95_reference','S2',45,95),('E8_calibrated','E8',.3344155844155844,.5120736237757514)]:
   vals=[x[key] for x in groups if x[key] is not None];k=sum(not lo<=v<=hi for v in vals);windows[name]=dict(misses=k,n=len(vals),missing=len(groups)-len(vals),rate=k/len(vals) if vals else None,exact95=interval(k,len(vals)) if vals else None)
  tables[label]=dict(cohorts=groups,bands=bands,windows=windows,unknown_cohorts=sum(x['unknown']>0 for x in groups),missing_groups=sum(x['E8_missing'] for x in groups))
 paired=[dict(block=i,S2_difference=abs(cs[2*i]['S2']-cs[2*i+1]['S2']),S2_union=ds[i]['S2'],E8_difference=abs(cs[2*i]['E8']-cs[2*i+1]['E8']) if cs[2*i]['E8'] is not None and cs[2*i+1]['E8'] is not None else None,E8_union=ds[i]['E8'],joint_rates=[cs[2*i]['joint']/8,cs[2*i+1]['joint']/8,ds[i]['joint']/16],joint_change=ds[i]['joint']/16-cs[2*i]['joint']/8) for i in range(24)]
 langs={}
 for lang in ('en','fi'):
  rr=[x for x in rows if x['language']==lang];langs[lang]=dict(n=len(rr),S2=quant([x['S2'] for x in rr]),E8=quant([x['E8'] for x in rr]),joint=sum(x['joint'] is True for x in rr),unknown=sum(x['joint'] is None for x in rr),floor_pass={k:sum(x['hits'][k] is True for x in rr) for k in GRAPH.NAMES},floor_unknown={k:sum(x['hits'][k] is None for x in rr) for k in GRAPH.NAMES})
 return dict(tables=tables,paired=paired,paired_spread={k:quant([p[k] for p in paired]) for k in ('S2_difference','E8_difference','joint_change')},language=langs)
def generate(jobs,dest):
 env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(F),EDIT_NAMESPACE='271000000',UV_THREADPOOL_SIZE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'generate.cjs'),str(jobs),str(dest)],env=env,check=True)
def scoring(raw,dest):
 with open(dest,'x') as f:
  for line in open(raw):f.write(json.dumps(score(json.loads(line)),separators=(',',':'))+'\n')
def readrows(p):return [json.loads(x) for x in open(p)]
if __name__=='__main__':
 mode=sys.argv[1];dest=G/sys.argv[2];dest.mkdir(parents=True,exist_ok=False);start=time.monotonic()
 if mode in ('pilot','full'):
  jobs=json.loads((P/('PILOT_JOBS.json' if mode=='pilot' else 'JOBS.json')).read_text());dump(dest/'jobs.json',jobs)
  generate(dest/'jobs.json',dest/'raw.jsonl');scoring(dest/'raw.jsonl',dest/'scores.jsonl');rows=readrows(dest/'scores.jsonl')
  if mode=='pilot':
   assert [(r['trial'],r['cohort']) for r in rows]==[(j['trial'],j['cohort']) for j in jobs]
   v=[cohort(rows[i:i+8],8) for i in range(0,24,8)];dump(dest/'summary.json',v);(dest/'report.md').write_text('# Pilot cohort\n\n'+json.dumps(v,sort_keys=True)+'\n')
  else:
   dump(dest/'sealed.json',{'raw':sha(dest/'raw.jsonl'),'scores':sha(dest/'scores.jsonl'),'groups':len(rows),'before_summary':True});v=summarize(rows);dump(dest/'summary.json',v);(dest/'report.md').write_text(report.render(v))
  print(json.dumps({'mode':mode,'seconds':time.monotonic()-start,'groups':len(rows)}),flush=True)
