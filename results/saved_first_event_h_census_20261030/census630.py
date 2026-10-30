import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']: os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import json, pathlib, hashlib, itertools, collections, math, random, time, datetime, subprocess, sys
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'; G.mkdir(exist_ok=True)
os.environ.update(NOITA_DATA_ROOT=str(ROOT),TMPDIR=str(G),XDG_CACHE_HOME=str(G/'cache'))
START=time.monotonic(); ROLES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; LENS=[98,102,117,101,136,123,118,119,113]
BASE={'597':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/qt_locked_cells_independent_replication_20261030/generated/main'),'598':pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main')}
ARMS={'597':['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3'],'598':['K0','LF4_TC6']}
def save(p,x):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def stamp(stage):
 now=datetime.datetime.now(datetime.timezone.utc).isoformat(); elapsed=time.monotonic()-START
 with (G/'clock.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now,awake_seconds=elapsed))+'\n')
 print(stage,now,round(elapsed,2),flush=True);assert elapsed<10800

def scan(b, fault=None):
 risk=[0]*64; hit=[0]*64; recurrent=[0]*64; opp=[0]*64
 for i,j in itertools.combinations(range(9),2):
  a,c=b[i],b[j]; n=min(len(a),len(c)); d=next((x for x in range(n) if a[x]!=c[x]),None)
  if d is None or d==0:continue
  if fault=='shift':d+=1
  alive=True
  for lag in range(1,65):
   pos=d+lag
   if pos>=n:break
   same=a[pos]==c[pos]; opp[lag-1]+=1; recurrent[lag-1]+=same
   if alive or fault=='risk':risk[lag-1]+=1;hit[lag-1]+=same
   if same:alive=False
 if fault=='recurrent':hit=recurrent[:]
 if fault=='144':risk=[36]*8+risk[8:]
 return dict(risk=risk,hit=hit,recurrent=recurrent,opportunity=opp)
def survival(b):
 out={k:[0]*64 for k in ['risk','hit','recurrent','opportunity']}
 for i,j in itertools.combinations(range(9),2):
  a,c=b[i],b[j];eq=[x==y for x,y in zip(a,c)];unequal=[k for k,x in enumerate(eq) if not x]
  if not unequal or unequal[0]==0:continue
  seq=eq[unequal[0]+1:unequal[0]+65]; first=next((k for k,x in enumerate(seq) if x),None)
  for k,v in enumerate(seq):
   out['opportunity'][k]+=1;out['recurrent'][k]+=int(v)
   if first is None or k<=first:out['risk'][k]+=1
   if first==k:out['hit'][k]+=1
 return out
def hstat(a):
 eh=sum(a['hit'][:4]);er=sum(a['risk'][:4]);lh=sum(a['hit'][4:8]);lr=sum(a['risk'][4:8]);v=None
 if not er or not lr:s='UNDEFINED_RISK'
 elif not eh and not lh:s='UNDEFINED_ZERO_ZERO'
 elif not eh:s='POSITIVE_INFINITY'
 else:
  from fractions import Fraction
  f=Fraction(lh*er,lr*eh);s='FINITE';v=[f.numerator,f.denominator]
 return dict(early_hits=eh,early_risk=er,late_hits=lh,late_risk=lr,status=s,value=v)
def num(h):return h['value'][0]/h['value'][1] if h['status']=='FINITE' else None
def threshold(h):return None if h['status'].startswith('UNDEFINED') else h['status']=='POSITIVE_INFINITY' or h['value'][0]*124>=175*h['value'][1]
def quant(v):
 if not v:return None
 v=sorted(v);return [v[max(0,math.ceil(len(v)*p)-1)] for p in [.025,.5,.975]]
def row(q,study,fn=scan):
 a=fn(q['S']);return dict(study=study,family=q['id'],trial=q['trial'],language=q['language'],book=q['book'],arrays=a,h=hstat(a))
def summary(rows,placement=True):
 out=[]
 for key,rs in sorted(group(rows,lambda r:(r['study'],r['family'],r['language'])).items()):
  hs=[r['h'] for r in rs];tot={k:sum(h[k] for h in hs) for k in ['early_hits','early_risk','late_hits','late_risk']}; fake={'hit':[tot['early_hits'],0,0,0,tot['late_hits'],0,0,0],'risk':[tot['early_risk'],0,0,0,tot['late_risk'],0,0,0]};p=hstat(fake)
  out.append(dict(study=key[0],family=key[1],language=key[2],n=len(rs),counts=tot,pooled=p,status=dict(collections.Counter(h['status'] for h in hs)),finite_quantiles=quant([num(h) for h in hs if num(h) is not None]),at_or_above=sum(threshold(h) is True for h in hs) if placement else None,defined=sum(threshold(h) is not None for h in hs) if placement else None))
 return out
def group(xs,key):
 d=collections.defaultdict(list)
 for x in xs:d[key(x)].append(x)
 return d
def paired(rows, reps=1000):
 out=[]
 for st in ARMS:
  sr=[r for r in rows if r['study']==st]; by={(r['trial'],r['family']):r for r in sr}; ts=sorted({r['trial'] for r in sr}); strata=group(ts,lambda t:(by[t,'K0']['language'],str(by[t,'K0']['book']['id'])))
  for reference,arm in itertools.combinations(ARMS[st],2):
   for lang in ['all','en','fi']:
    ids=[t for t in ts if lang=='all' or by[t,'K0']['language']==lang]; ss=[[t for t in vs if t in set(ids)] for vs in strata.values()];ss=[s for s in ss if s]
    def calc(tids):
     aa=[by[t,arm]['h'] for t in tids];bb=[by[t,reference]['h'] for t in tids];ret={}
     for tag,hit,risk in [('early','early_hits','early_risk'),('late','late_hits','late_risk')]:
      ar=sum(x[risk] for x in aa);br=sum(x[risk] for x in bb);ret[tag]=(sum(x[hit] for x in aa)/ar-sum(x[hit] for x in bb)/br) if ar and br else None
     dif=[num(a)-num(b) for a,b in zip(aa,bb) if num(a) is not None and num(b) is not None];ret['finite_H']=sum(dif)/len(dif) if dif else None;return ret
    rng=random.Random(630);vals={k:[] for k in ['early','late','finite_H']};missing=collections.Counter()
    for _ in range(reps):
     sample=[rng.choice(s) for s in ss for __ in s];c=calc(sample)
     for k,v in c.items():
      if v is None:missing[k]+=1
      else:vals[k].append(v)
    status=collections.Counter();th=collections.Counter()
    for t in ids:
     a,b=by[t,arm]['h'],by[t,reference]['h'];status[a['status']+' / '+b['status']]+=1;th[str(threshold(a))+' / '+str(threshold(b))]+=1
    out.append(dict(study=st,arm=arm,reference=reference,language=lang,n=len(ids),point=calc(ids),finite_complete=sum(num(by[t,arm]['h']) is not None and num(by[t,reference]['h']) is not None for t in ids),bootstrap_95={k:quant(v)[::2] if v else None for k,v in vals.items()},undefined_replicates={k:missing[k] for k in vals},status_pairs=dict(status),threshold_pairs=dict(th),replicates=reps,seed=630))
 return out
def finalize(rows,out,fail=False,bootstrap=True):
 out.mkdir(parents=True,exist_ok=True);summ=summary(rows);save(out/'summary.json',summ);save(out/'paired.json',paired(rows) if rows and bootstrap else []);save(out/'failure.json',{'status':'FAILED_CONTROL' if fail else 'PASS' if rows else 'EMPTY','rows':len(rows)})
 lines=['|Study|Family|Language|n|Early hits/risk|Late hits/risk|Finite H 2.5%, median, 97.5%|Statuses|Pooled H|At least 175/124 / defined|','|---|---|---|---:|---:|---:|---|---|---|---:|']
 for x in summ:
  c=x['counts'];lines.append(f"|{x['study']}|{x['family']}|{x['language']}|{x['n']}|{c['early_hits']}/{c['early_risk']}|{c['late_hits']}/{c['late_risk']}|{x['finite_quantiles']}|{x['status']}|{x['pooled']['value']} {x['pooled']['status']}|{x['at_or_above']}/{x['defined']}|")
 (out/'table.md').write_text('\n'.join(lines)+'\n');return summ

def fixture(spec):
 b=[[100000*j+i for i in range(80)] for j in range(9)]
 for pair,events,length in spec:
  i,j=pair;b[j][0]=b[i][0]
  for lag in events:b[j][1+lag]=b[i][1+lag]
  b[j]=b[j][:length]
 return b
# Expected arrays are constructed from literal pair specifications, independent of either scanner.
def expected(spec):
 out={k:[0]*64 for k in ['risk','hit','recurrent','opportunity']}
 for _,events,length in spec:
  for lag in range(1,min(64,length-2)+1):
   out['opportunity'][lag-1]+=1;out['recurrent'][lag-1]+=int(lag in events)
   if not events or lag<=min(events):out['risk'][lag-1]+=1
   if events and lag==min(events):out['hit'][lag-1]+=1
 return out
def controls():
 cases={'first1_5':[ ((0,1),[1],80),((2,3),[5],80)],'repeat':[ ((0,1),[2,5],80)],'bounds':[ ((0,1),[4,5,8,64],80)],'censor':[ ((0,1),[5],7)],'none':[ ((0,1),[],80)],'zero':[ ((0,1),[1],80),((2,3),[],80)],'infinity':[ ((0,1),[5],80),((2,3),[],80)]}
 for name,spec in cases.items():
  b=fixture(spec); eligible=[]
  for i,j in itertools.combinations(range(9),2):
   eq=[x==y for x,y in zip(b[i],b[j])];diff=[k for k,x in enumerate(eq) if not x]
   if diff and diff[0]>0:eligible.append((i,j))
  assert eligible==[x[0] for x in spec];assert scan(b)==survival(b)==expected(spec),name
 assert hstat(scan(fixture(cases['first1_5'])))['value']==[5,1]
 assert hstat(scan(fixture(cases['repeat'])))['status']=='UNDEFINED_RISK'
 assert hstat(scan(fixture(cases['none'])))['status']=='UNDEFINED_ZERO_ZERO'
 assert hstat(scan(fixture(cases['zero'])))['value']==[0,1]
 assert hstat(scan(fixture(cases['infinity'])))['status']=='POSITIVE_INFINITY'
 b=fixture([]);b[1]=b[0][:];assert scan(b)==survival(b)==expected([])
 faults={}
 for fault in ['recurrent','risk','shift','144']:
  faults[fault]=any(scan(fixture(s),fault)!=expected(s) for s in cases.values());assert faults[fault]
 def q(spec,t):return dict(id='instrument',trial=t,language='en',book='test',S=fixture(spec))
 early=row(json.loads(json.dumps(q([((0,1),[1],80),((2,3),[],80)],1))),'fixture');late=row(json.loads(json.dumps(q([((0,1),[5],80),((2,3),[],80)],2))),'fixture')
 assert early['h']['status']=='FINITE' and late['h']['status']=='POSITIVE_INFINITY'
 out=G/'rehearsal';finalize([early,late],out,bootstrap=False);x=json.loads((out/'summary.json').read_text());assert x[0]['status']=={'FINITE':1,'POSITIVE_INFINITY':1} and x[0]['finite_quantiles']==[0,0,0]
 extras=[row(q(s,i+3),'fixture') for i,s in enumerate([cases['repeat'],cases['none']])];finalize([early,late]+extras,out/'all',fail=True,bootstrap=False);assert json.loads((out/'all'/'failure.json').read_text())['status']=='FAILED_CONTROL';
 try:finalize([{'study':'fixture'}],out/'missing')
 except KeyError:finalize([],out/'missing',fail=True)
 else:raise AssertionError('missing field accepted')
 assert json.loads((out/'missing'/'failure.json').read_text())['status']=='FAILED_CONTROL'
 finalize([],out/'empty');assert json.loads((out/'empty'/'summary.json').read_text())==[]
 save(D/'CONTROLS.json',dict(status='PASS',fixtures=list(cases)+['identical','zero_prefix'],isolated_pair_proof=True,expected_literal_event_scans=True,mutants_rejected=faults,writer='JSON and Markdown: finite, infinity, undefined risk, undefined zero/zero, empty, failure; full packet JSON early-to-late',finite_5=hstat(scan(fixture(cases['first1_5']))),repeat=hstat(scan(fixture(cases['repeat'])))))

def authenticate():
 old=json.loads((ROOT/'results/saved_qt_lf4_run_census_20261030/INPUTS.json').read_text()); inputs=[];allp={};scores={}; jobs={}
 for st,base in BASE.items():
  study=ROOT/('results/qt_locked_cells_independent_replication_20261030' if st=='597' else 'results/lf4_k0_corner_rate_precision_20261030'); manifest=json.loads((study/'GENERATED_MANIFEST.json').read_text())['files']
  for name in ['jobs.json','packets.jsonl','scores.json' if st=='597' else 'scores.jsonl']:
   f=base/name;b=f.read_bytes(); sha=hashlib.sha256(b).hexdigest();ref=next(x for x in manifest if x['path'].endswith('/main/'+name));prev=next(x for x in old['files'] if x['path']==str(f));assert len(b)==ref['bytes']==prev['bytes'] and sha==ref['sha256']==prev['sha256'];inputs.append(dict(study=st,path=str(f),bytes=len(b),sha256=sha))
  jobs[st]=json.loads((base/'jobs.json').read_text());allp[st]=[json.loads(l) for l in (base/'packets.jsonl').open()];scores[st]=json.loads((base/'scores.json').read_text()) if st=='597' else [json.loads(l) for l in (base/'scores.jsonl').open()]
  p=allp[st]; assert len(p)==(320 if st=='597' else 512); ids={(q['trial'],q['id']) for q in p};assert len(ids)==len(p) and ids=={(q['trial'],q['id']) for q in scores[st]}
  if st=='597': assert {q['trial'] for q in p}==set(jobs[st]['trials'])
  else: assert ids=={(q['trial'],q['id']) for q in jobs[st]}
  blocks=group(p,lambda q:q['trial']);assert all([q['id'] for q in v]==ARMS[st] for v in blocks.values());assert all(q['stage']=='main' and not q['control'] and list(map(len,q['S']))==LENS and list(map(len,q['pt']))==LENS for q in p)
  for v in blocks.values():assert len({(q['language'],str(q['book']),q['source_hash']) for q in v})==1
  inputs.append(dict(study=st,blocks=len(blocks),arms=ARMS[st],quotas=dict(collections.Counter(q['language']+'/'+str(q['book']['id']) for q in p if q['id']=='K0')),identities=sorted([list(x) for x in ids])))
 save(D/'INPUTS.json',dict(files_and_identities=inputs,roles=ROLES,lengths=LENS,definition='d first mismatch; lag starts d+1; risks survive first postfork equality',duplicate_search='IDEAS, research map and both study notes: no identical completed first-event H census',source='original committed GENERATED_MANIFEST and study INPUTS/REPRODUCE; prior independent INPUTS cross-check'))
 return allp,scores,jobs

def codec(k,seq,decode=False):
 def inv(p):
  x=[0]*len(p)
  for i,v in enumerate(p):x[v]=i
  return x
 pos=inv(k['deck']);acts=[inv(x) for x in k['actions']];blank=inv(k['S']);history=[];queue=[None]*k['d'];last=None;out=[];n=len(k['read'])
 for value in seq:
  typ=k['kind'];shift=0 if typ=='K0' else sum(history) if typ=='LF4' else sum(x+1 for x in queue if x is not None)
  sites=[k['read'][(shift-i if typ=='LF4' else shift+i)%n] for i in range(n)]
  if k['guard'] and last is not None and pos[last] in sites:sites[sites.index(pos[last])]=k['spare']
  a=sites.index(pos[value]) if decode else value;c=value if decode else pos.index(sites[a]);out.append(a if decode else c)
  old=queue.pop(0) if typ=='QT' else a;move=blank if old is None else acts[old];pos=[move[p] for p in pos]
  if typ=='QT':queue.append(a)
  if typ=='LF4':history=(history+[a])[-3:]
  last=c
 return out
def physical(q):
 for pt,c in zip(q['pt'],q['S']):assert codec(q['key'],pt)==c and codec(q['key'],c,True)==pt

def pick(p,n):
 ids=[]
 for lang in ['en','fi']:ids+=sorted({q['trial'] for q in p if q['language']==lang})[:n//2]
 return ids

def regen(st,ids,jobs,p):
 d=G/('regen'+st);d.mkdir(exist_ok=True);j=d/'jobs.json';o=d/'packets.jsonl';o.unlink(missing_ok=True)
 if st=='597':
  save(j,{'trials':ids,'stage':'main'});env=dict(os.environ,EDIT_NAMESPACE='597000000');cmd=['node','--single-threaded','--v8-pool-size=1',str(ROOT/'results/qt_locked_cells_independent_replication_20261030/generate597.cjs'),str(j),str(o)]
 else:
  save(j,[q for q in jobs if q['trial'] in ids]);env=dict(os.environ,EDIT_NAMESPACE='582000000');cmd=['node','--single-threaded','--v8-pool-size=1','-e','require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)',str(D/'worker630.cjs'),str(j),str(o),str(time.time()+3600)]
 subprocess.run(cmd,cwd=ROOT,env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 old={(q['trial'],q['id']):q for q in p};new=[json.loads(l) for l in o.open()];assert len(new)==len(ids)*len(ARMS[st])
 for q in new:assert q==old[q['trial'],q['id']];physical(q)
 return len(new)

def main():
 stamp('start');p,s,j=authenticate();stamp('authentication');controls();stamp('controls');t=time.monotonic();pilot=[]
 for st in BASE:
  ids=pick(p[st],4);score={(x['trial'],x['id']):x for x in s[st]}
  for q in p[st]:
   if q['trial'] in ids:
    physical(q);a=scan(q['S']);assert a==survival(q['S']);z=score[q['trial'],q['id']];assert a['recurrent']==z['lag_counts'] and a['opportunity']==z['opportunities'];pilot.append(row(q,st))
 finalize(pilot,G/'pilot');raw=time.monotonic()-t
 t=time.monotonic()
 for st in BASE:regen(st,pick(p[st],4),j[st],p[st])
 regen_time=time.monotonic()-t;forecast=2*(raw*64+regen_time*2)+1200
 save(D/'PILOT.json',dict(status='PASS' if forecast<5400 else 'UNPOWERED_RUNTIME',blocks_per_study=4,carriers=len(pilot),seconds=raw,regeneration_four_blocks_each_seconds=regen_time,conservative_forecast_seconds=forecast,formula='2*(full pipeline extrapolated 64x pilot + eight-block regeneration) + 1200 delivery',physical_and_archived_arrays=True));stamp('pilot');assert forecast<5400
 rows=[]
 for st in BASE:
  for q in p[st]:rows.append(row(q,st))
 save(G/'main/rows.json',rows);save(G/'main/synthetic_preplacement.json', summary(rows,placement=False));stamp('synthetic_summary_before_published_scalar');finalize(rows,G/'main');stamp('census')
 rebuilt=[row(q,st,survival) for st in BASE for q in p[st]];assert rows==rebuilt;save(G/'rebuild/rows.json',rebuilt);finalize(rebuilt,G/'rebuild')
 for f in ['rows.json','summary.json','paired.json','failure.json','table.md']:assert (G/'main'/f).read_bytes()==(G/'rebuild'/f).read_bytes()
 regenerated={st:regen(st,pick(p[st],8),j[st],p[st]) for st in BASE};save(D/'REBUILD.json',dict(status='PASS',carriers=len(rows),all_64_arrays_equal=True,canonical_json_and_tables_equal=True,regenerated_arms=regenerated,physical_encode_decode=True,shared_dependency='pinned source/key generator, independent inverse-location physical replay'))
 for name in ['summary.json','paired.json','table.md']:(D/name.upper()).write_bytes((G/'main'/name).read_bytes())
 stamp('rebuild');stamp('manifest');files=[]
 for f in sorted(G.rglob('*')):
  if f.is_file():b=f.read_bytes();files.append(dict(path=str(f.relative_to(D)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 save(D/'GENERATED_MANIFEST.json',dict(files=files))
if __name__=='__main__':main()
