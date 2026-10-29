import collections,datetime,hashlib,json,math,sys,time
from fractions import Fraction as F
from pathlib import Path
from scalars import flatness,b,c6,direct_c6,s2
R=Path(__file__).resolve().parent; G=R/'generated'; G.mkdir(exist_ok=True)
INV=Path('results/canonical_saved_card_census_20261029/COHORT_INVENTORY.json')
REF={'mathematical':{'flatness':F(159644,1027),'b':F(8096,73),'S2':F(66),'C6':F('32.5091324')},'threshold':{'b':F('110.904'),'S2':F(66),'C6':F('32.5091324')}}
FLOAT={'flatness':155.4469328140214,'b':110.9041095890411,'S2':66,'C6':32.5091324}
def stamp(stage,**kwargs):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-datetime.datetime.fromisoformat('2026-10-29T17:47:10+00:00')).total_seconds()
 if elapsed>9600:raise RuntimeError('delivery reserve reached')
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed=elapsed,**kwargs))+'\n')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pins():
 for p in json.loads((R/'ALLOWLIST.json').read_text()):
  q=Path(p['path'])
  if not q.is_file() or q.stat().st_size!=p['bytes'] or digest(q)!=p['sha256']:raise ValueError('missing or mismatched pin '+str(q))
def pack(x):return None if x is None else [x.numerator,x.denominator]
def rank(values,ref):
 values=sorted(x for x in values if x is not None);n=len(values)
 if not n:return dict(n=0,missing=True)
 lo=sum(x<ref for x in values); eq=sum(x==ref for x in values);hi=n-lo-eq
 return dict(n=n,lower=lo,equal=eq,upper=hi,lower_add_one=[1+lo+eq,n+1],upper_add_one=[1+hi+eq,n+1],order_ranks=[(n+39)//40,(39*n+39)//40],endpoints=[pack(values[(n+39)//40-1]),pack(values[(39*n+39)//40-1])],reference=pack(ref))
def rank_alt(values,ref):
 v=sorted(x for x in values if x is not None);n=len(v);le=sum(x<=ref for x in v);ge=sum(x>=ref for x in v);eq=le+ge-n
 return {'n':n,'lower':n-ge,'equal':eq,'upper':n-le,'lower_add_one':[1+le,n+1],'upper_add_one':[1+ge,n+1],'order_ranks':[math.ceil(n/40),math.ceil(39*n/40)],'endpoints':[pack(v[math.ceil(n/40)-1]),pack(v[math.ceil(39*n/40)-1])],'reference':pack(ref)}
def uid(q,source,phase):return '|'.join((source,'fresh' if phase=='main' else phase,q['id'],'none' if q.get('control') is None else 'shuffle' if q['control'] else 'original',str(q['trial'])))
def packets():
 inv=json.loads(INV.read_text()); cohort={x['cohort']:x for x in inv}; pins0=json.loads((R/'ALLOWLIST.json').read_text()); seen=set(); counter=collections.Counter();books=collections.defaultdict(collections.Counter);langs=collections.defaultdict(collections.Counter)
 for pin in pins0:
  path=Path(pin['path'])
  if not path.name.endswith('_packets.jsonl'):continue
  source=path.parents[1].name.removesuffix('_20261029');phase=path.name.split('_')[0];sp=Path(str(path).replace('packets.jsonl','scores.jsonl'))
  scores={(q['id'],q.get('control'),q['trial']):q for q in map(json.loads,sp.open())}
  for q in map(json.loads,path.open()):
   u=uid(q,source,phase);co=u.rsplit('|',1)[0];k=(q['id'],q.get('control'),q['trial']); v=scores[k]
   if u in seen or co not in cohort or q['trial'] not in cohort[co]['trials'] or q['language']!=v['language'] or q['book']!=v['book']:raise ValueError('identity mismatch '+u)
   seen.add(u);counter[co]+=1;langs[co][q['language']]+=1;books[co][str(q['book']['id'] if isinstance(q['book'],dict) else q['book'])]+=1
   yield u,q
 for co,m in cohort.items():
  if counter[co]!=m['n'] or langs[co]!=m['languages'] or books[co]!=m['books']:raise ValueError('cohort inventory mismatch '+co)
def compute(q):
 s=q['S'];z,o=s2(s)
 return {'flatness':flatness(x for a in s for x in a),'b':b(s),'C6':c6(s),'S2':F(z),'opportunities':o}
def direct(q):
 s=q['S'];ms=(24,24,24,5,9,5,20,20,20); vals=[x for a in s for x in a];cut=[x for a,k in zip(s,ms) for x in a[k:]]
 def f(v):return sum((F(v.count(i))-F(len(v),83))**2 for i in range(83))*F(83,len(v)) if v else None
 counts=0;ops=0
 for i,a in enumerate(s):
  for z in s[:i]:
   end=min(len(a),len(z));diff=[j for j in range(end) if a[j]!=z[j]]
   if diff and diff[0]>0:
    d=diff[0]; p=range(d+1,min(end,d+33));ops+=len(p);counts+=sum(a[j]==z[j] for j in p)
 return {'flatness':f(vals),'b':f(cut),'C6':direct_c6(s),'S2':F(counts),'opportunities':ops}
def tables(rows):
 out={}
 for co,rs in rows.items():
  out[co]={}
  for mode,refs in REF.items():
   out[co][mode]={}
   for field,ref in refs.items():
    vs=[x[field] for x in rs]; t=rank(vs,ref)
    if t!=rank_alt(vs,ref):raise ValueError('independent rank mismatch '+co+' '+field)
    out[co][mode][field]=t
 return out
def pilot():
 stamp('before_pilot');pins();start=time.monotonic(); inv=json.loads(INV.read_text()); witness={x['uid']:x for x in json.loads(Path('results/canonical_census_fold_redteam_20261029/RANK_WITNESS_201.json').read_text())['witnesses']}; selected={co['cohort']:set(co['trials'][:2]) for co in inv}; result=[];seen=set(); rows=collections.defaultdict(list)
 for u,q in packets():
  co=u.rsplit('|',1)[0]
  if q['trial'] not in selected[co] and u not in witness:continue
  a=compute(q);z=direct(q)
  if a!=z:raise ValueError('independent arithmetic '+u)
  if u in witness:
   w=witness[u];assert str(a[w['field']])==w['exact_rational'];seen.add(u)
  if q['trial'] in selected[co]:rows[co].append(a)
  result.append(u)
 assert len(seen)==5 and sum(map(len,rows.values()))==38 and len(rows)==19
 assert rank([F(1)-F(1,100),F(1),F(1)+F(1,100)],F(1))['lower_add_one']==[3,4]
 assert rank([F(1)-F(1,100),F(1),F(1)+F(1,100)],F(1))['upper_add_one']==[3,4]
 t=tables(rows);assert len(t)==19
 elapsed=time.monotonic()-start
 data={'selected_38':{k:sorted(v) for k,v in selected.items()},'witnesses':sorted(seen),'independent_checks':len(result),'seconds':elapsed,'conservative_forecast_seconds':elapsed*85+1200,'status':'PASS'}
 (R/'PILOT.json').write_text(json.dumps(data,indent=2)+'\n');stamp('pilot_checkpoint',**{'seconds':elapsed});print(json.dumps(data))
def export_tables(rows,path):
 out=tables(rows)
 Path(path).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 return out

def verify_table(path,rows):
 try:
  data=json.loads(Path(path).read_text())
 except (OSError,ValueError):return 'INCOMPLETE'
 return 'PASS' if data==tables(rows) else 'DISCREPANCY'

def run():
 stamp('before_census');pins();seal=json.loads((R/'SEAL.json').read_text())
 for p,h in seal.items():
  if digest(p)!=h:raise ValueError('sealed file changed '+p)
 rows=collections.defaultdict(list);f=(G/'ROWS.jsonl').open('w');count=0
 try:
  for u,q in packets():
   v=compute(q);co=u.rsplit('|',1)[0]; rows[co].append(v);item={'uid':u,'cohort':co,'language':q['language'],'book':q['book'],'key_hash':q.get('key_hash'),'source_hash':q.get('source_hash'),'baseline_source_hash':q.get('baseline_source_hash'),'scalars':{k:pack(x) if k!='opportunities' else x for k,x in v.items()}}; f.write(json.dumps(item,separators=(',',':'))+'\n'); count+=1
 finally:f.close()
 assert count==3200 and len(rows)==19
 out=export_tables(rows,G/'TABLES.json'); assert verify_table(G/'TABLES.json',rows)=='PASS'
 dist={co:{field:[pack(v) for v in sorted(x[field] for x in rs if x[field] is not None)] for field in ['flatness','b','C6','S2']} for co,rs in rows.items()};(G/'DISTRIBUTIONS.json').write_text(json.dumps(dist,separators=(',',':'))+'\n')
 stamp('census_checkpoint',rows=count,cohorts=len(rows));print('CENSUS',count,len(rows))
if __name__=='__main__':
 {'pilot':pilot,'census':run}[sys.argv[1]]()
