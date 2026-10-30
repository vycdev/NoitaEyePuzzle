import os
for n in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[n]='1'
import json,hashlib,time,datetime,pathlib,random,collections,itertools,math,subprocess,shutil
from fractions import Fraction
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parents[1]; G=P/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030'); LOCAL=ROOT/'results/dice24_five_six_floor_fresh_20261030'; START=float(os.environ.get('START659','1793356893')); LIMIT=7200
A=('DICE24','K0','DICE24_NULL','K0_NULL'); L=[98,102,117,101,136,123,118,119,113]
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000',PYTHONDONTWRITEBYTECODE='1')
def checkpoint(s):
 now=time.time(); x={'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':now-START}; print(x,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 if now-START>=LIMIT:raise TimeoutError(s)
def save(p,x):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pairs(b):
 for i,j in itertools.combinations(range(len(b)),2):
  x,y=b[i],b[j]; n=min(len(x),len(y)); d=next((k for k in range(n) if x[k]!=y[k]),n)
  if 0<d<n:yield i,j,d,[k-d for k in range(d+1,min(n,d+65)) if x[k]==y[k]],min(64,n-d-1)
def events(b,fault=None):
 arrays=[[0]*64 for _ in range(4)]
 for i,j,d,hits,n in pairs(b):
  first=min(hits,default=65)
  for t in range(1,n+1):
   z=t-1; hit=t in hits
   arrays[0][z]+=1;arrays[1][z]+=hit
   at=t<=first or fault=='continued-risk'
   arrays[2][z]+=at
   arrays[3][z]+=hit and (at or fault=='recurrent-as-first')
 if fault=='shifted-lag':arrays=[a[1:]+[0] for a in arrays]
 if fault=='fixed144-denominator':arrays[2]=[144]*64
 return arrays
def boolean(b):
 out=[[0]*64 for _ in range(4)]
 for a in range(9):
  for c in range(a+1,9):
   x,y=b[a],b[c];n=min(len(x),len(y));d=0
   while d<n and x[d]==y[d]:d+=1
   if d==0 or d==n:continue
   alive=True
   for k in range(d+1,min(n,d+65)):
    z=k-d-1;same=x[k]==y[k]
    out[0][z]+=1;out[1][z]+=same
    if alive:
     out[2][z]+=1;out[3][z]+=same
     if same:alive=False
 return out
def stat(count):
 eh,er,lh,lr=count
 if not er or not lr:return {'status':'UNDEFINED_RISK','value':None}
 if not eh and not lh:return {'status':'UNDEFINED_ZERO_ZERO','value':None}
 if not eh:return {'status':'POSITIVE_INFINITY','value':None}
 v=Fraction(lh*er,lr*eh);return {'status':'FINITE','value':[v.numerator,v.denominator]}
def counts(arr):return [sum(arr[3][:4]),sum(arr[2][:4]),sum(arr[3][4:8]),sum(arr[2][4:8])]
def row(q,fn):
 arr=fn(q['S']);c=counts(arr)
 return {'trial':q['trial'],'arm':q['id'],'language':q['language'],'book':q['book']['id'],'arrays':arr,'counts':c,'H':stat(c)}
def quant(vals,p):
 vals=sorted(vals)
 if not vals:return None
 v=vals[max(0,math.ceil(p*len(vals))-1)];return [v.numerator,v.denominator]
def group(rows,placement=False):
 valid=[r for r in rows if r.get('H') is not None];c=[sum(r['counts'][i] for r in valid) for i in range(4)]; sts=collections.Counter(r['H']['status'] for r in valid); finite=[Fraction(*r['H']['value']) for r in valid if r['H']['status']=='FINITE']; z={'n':len(rows),'counts':c,'pooled':stat(c),'statuses':dict(sorted(sts.items())),'missing':sum(r.get('state')=='missing' for r in rows),'FAIL':sum(r.get('state')=='FAIL' for r in rows),'finite_quantiles':[quant(finite,p) for p in (.025,.5,.975)]}
 if placement:z['at_or_above']=sum(r['H']['status']=='POSITIVE_INFINITY' or (r['H']['status']=='FINITE' and 124*r['H']['value'][0]>=175*r['H']['value'][1]) for r in valid);z['defined']=len(finite)+sts['POSITIVE_INFINITY']
 return z
def summarise(rows,indices,placement=False):
 groups={}; keys=[('all',lambda r:True)]+[(f'language/{l}',lambda r,l=l:r['language']==l) for l in sorted(set(r['language'] for r in rows))]+[(f'book/{l}/{b}',lambda r,l=l,b=b:r['language']==l and r['book']==b) for l,b in sorted({(r['language'],r['book']) for r in rows})]
 for label,pred in keys:
  for a in A:groups[label+'/'+a]=group([r for r in rows if pred(r) and r['arm']==a],placement)
 by={(r['trial'],r['arm']):r for r in rows}; contrasts={}
 for a,b in [('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0')]:
  tids=sorted(t for t,x in by if x==a and (t,b) in by and by[t,a].get('H') is not None and by[t,b].get('H') is not None); cross=collections.Counter(by[t,a]['H']['status']+'/'+by[t,b]['H']['status'] for t in tids); finite=[t for t in tids if by[t,a]['H']['status']==by[t,b]['H']['status']=='FINITE']
  def differences(ts):
   ca=[sum(by[t,a]['counts'][i] for t in ts) for i in range(4)];cb=[sum(by[t,b]['counts'][i] for t in ts) for i in range(4)]
   return [Fraction(ca[0],ca[1])-Fraction(cb[0],cb[1]) if ca[1] and cb[1] else None,Fraction(ca[2],ca[3])-Fraction(cb[2],cb[3]) if ca[3] and cb[3] else None]
  point=differences(tids);boot=[differences([t for t in ix if t in tids]) for ix in indices]; iv=[]
  for k in range(2):
   v=[x[k] for x in boot if x[k] is not None];iv.append({'undefined':len(boot)-len(v),'interval':[quant(v,.025),quant(v,.975)]})
  finite_boot=[]; mean_boot=[]; status_boot=[]
  for ix in indices:
   eligible=[t for t in ix if t in finite];finite_boot.append((len(eligible),quant([Fraction(*by[t,a]['H']['value'])-Fraction(*by[t,b]['H']['value']) for t in eligible],.5)));mean_boot.append(sum((Fraction(*by[t,a]['H']['value'])-Fraction(*by[t,b]['H']['value']) for t in eligible),Fraction())/len(eligible) if eligible else None);status_boot.append(collections.Counter(by[t,a]['H']['status']+'/'+by[t,b]['H']['status'] for t in ix if t in tids))
  mean_point=sum((Fraction(*by[t,a]['H']['value'])-Fraction(*by[t,b]['H']['value']) for t in finite),Fraction())/len(finite) if finite else None
  contrasts[a+'-'+b]={'finite_H_difference_mean':[mean_point.numerator,mean_point.denominator] if mean_point is not None else None,'finite_mean_bootstrap_interval':[quant([v for v in mean_boot if v is not None],.025),quant([v for v in mean_boot if v is not None],.975)],'finite_bootstrap_complete_denominators':[x[0] for x in finite_boot],'finite_bootstrap_undefined':sum(x[1] is None for x in finite_boot),'finite_bootstrap_median_interval':[quant([Fraction(*x[1]) for x in finite_boot if x[1] is not None],.025),quant([Fraction(*x[1]) for x in finite_boot if x[1] is not None],.975)],'status_bootstrap':{k:[quant([Fraction(x[k],len(tids)) for x in status_boot],.025),quant([Fraction(x[k],len(tids)) for x in status_boot],.975)] for k in sorted(cross)} if tids else {},'status_pairs':dict(sorted(cross.items())),'complete_finite_n':len(finite),'finite_H_difference_median':quant([Fraction(*by[t,a]['H']['value'])-Fraction(*by[t,b]['H']['value']) for t in finite],.5),'pooled_hazard_difference':[[v.numerator,v.denominator] if v is not None else None for v in point],'bootstrap':iv}
 return {'groups':groups,'contrasts':contrasts,'bootstrap_seed':6592026,'replicates':len(indices)}
def make_indices(rows,n=1000):
 blocks={r['trial']:(r['language'],r['book']) for r in rows};strata=collections.defaultdict(list)
 for t,s in sorted(blocks.items()):strata[s].append(t)
 rng=random.Random(6592026);return [[rng.choice(ts) for s,ts in sorted(strata.items()) for _ in ts] for _ in range(n)]
def write_report(rows,base,indices,placement=False,failed_control=False,budget_stop=False):
 s=summarise(rows,indices,placement)
 if failed_control or budget_stop or not rows or any(r.get('H') is None for r in rows):s['run_status']='FAILED_CONTROL' if failed_control else 'BUDGET_STOP' if budget_stop else 'INCOMPLETE'
 save(str(base)+'.json',s)
 lines=['# Synthetic first-event hazard census','','| Group | n | early hits/risk | late hits/risk | status masses | pooled H | finite quantiles |','|---|---:|---:|---:|---|---|---|']
 for k,v in sorted(s['groups'].items()):
  c=v['counts'];lines.append(f"| {k} | {v['n']} | {c[0]}/{c[1]} | {c[2]}/{c[3]} | {json.dumps(v['statuses'],sort_keys=True)} | {v['pooled']} | {v['finite_quantiles']} |")
 pathlib.Path(str(base)+'.md').write_text('\n'.join(lines)+'\n');return s
def fixture(spec):
 b=[[100000*i+k for k in range(L[i])] for i in range(9)]
 for i,j,d,hs,n in spec:
  for k in range(d):b[j][k]=b[i][k]
  for h in hs:
   if d+h<n:b[j][d+h]=b[i][d+h]
  b[i]=b[i][:n];b[j]=b[j][:n]
 return b
def literal(spec):
 out=[[0]*64 for _ in range(4)]
 for i,j,d,hs,n in spec:
  for h in range(1,min(64,n-d-1)+1):
   out[0][h-1]+=1;out[1][h-1]+=h in hs
   if not any(x<h for x in hs):out[2][h-1]+=1;out[3][h-1]+=h in hs
 return out
def controls():
 cases={'two':[(0,1,2,[1],98),(2,3,2,[5],98)],'repeat':[(0,1,2,[2,5],98)],'none':[],'no_return':[(0,1,2,[],98)],'zero':[(0,1,2,[4],98),(2,3,2,[],98)],'inf':[(0,1,2,[5],98)],'truncated':[(0,1,2,[8],7)],'boundaries':[(0,1,2,[1,4,5,8,64,65],98)],'four':[(0,1,2,[4],98)],'eight':[(0,1,2,[8],98)],'sixtyfour':[(0,1,2,[64,65],98)],'sixtyfive':[(0,1,2,[65],98)]}
 receipt={}
 for name,spec in cases.items():
  expected=literal(spec);actual=events(fixture(spec));assert actual==expected==boolean(fixture(spec)),name
  receipt[name]={'expected':expected,'actual':actual,'H':stat(counts(actual))}
 assert counts(receipt['two']['actual'])==[1,5,1,1] and stat([1,5,1,1])['value']==[5,1]
 assert counts(receipt['repeat']['actual'])==[1,2,0,0] and receipt['repeat']['H']['status']=='UNDEFINED_RISK'
 assert receipt['zero']['H']['value']==[0,1] and receipt['inf']['H']['status']=='POSITIVE_INFINITY' and receipt['no_return']['H']['status']=='UNDEFINED_ZERO_ZERO' and receipt['none']['H']['status']=='UNDEFINED_RISK'
 assert sum(receipt['sixtyfive']['actual'][1])==0
 identical=fixture([]);identical[1][:98]=identical[0][:98];assert events(identical)==literal([])==boolean(identical)
 receipt['identical_shorter']={'expected':literal([]),'actual':events(identical)}
 mutants={}
 for f in ('recurrent-as-first','continued-risk','shifted-lag','fixed144-denominator'):
  spec=cases['repeat'];expected=literal(spec);actual=events(fixture(spec),f);assert expected!=actual;mutants[f]={'expected':expected,'actual':actual}
 # Exercise the actual consumer with 128 complete matched blocks, and special states.
 rows=[]
 for t in range(128):
  for a in A:
   c=[1,5,1,1] if a in ('DICE24','DICE24_NULL') else [1,4,1,2]
   rows.append({'trial':t,'arm':a,'language':'en' if t<64 else 'fi','book':t%2,'counts':c,'H':stat(c)})
 ix=make_indices(rows);r=write_report(rows,G/'control',ix);assert r['groups']['all/DICE24']['finite_quantiles']==[[5,1]]*3 and r['groups']['all/K0']['finite_quantiles']==[[2,1]]*3
 assert r['groups']['all/DICE24']['pooled']['value']==[5,1] and r['contrasts']['DICE24-K0']['pooled_hazard_difference']==[[-1,20],[1,2]]
 for x in r['contrasts']['DICE24-K0']['bootstrap']:assert x['undefined']==0 and x['interval'][0]==x['interval'][1]
 import reconstruct659
 assert reconstruct659.reconstruct(rows,ix,False)==r and reconstruct659.markdown(r)==(G/'control.md').read_text()
 special=[stat(x)['status'] for x in ([0,1,1,1],[0,1,0,1],[1,1,0,0])];assert special==['POSITIVE_INFINITY','UNDEFINED_ZERO_ZERO','UNDEFINED_RISK']
 # Explicit failure states are carried separately and cannot be silently promoted to a census.
 gate={x:('PASS' if x=='complete' else 'INCOMPLETE') for x in ('complete','missing','FAIL','empty','FAILED_CONTROL','budget-stop')};assert all(gate[x]=='INCOMPLETE' for x in gate if x!='complete')
 special_rows=[{'trial':1000+i,'arm':'DICE24','language':'en','book':1,'counts':c,'H':stat(c)} for i,c in enumerate(([0,1,1,1],[0,1,0,1],[1,1,0,0]))]+[{'trial':1010+i,'arm':'DICE24','language':'en','book':1,'state':v,'H':None} for i,v in enumerate(('missing','FAIL'))]
 sp=write_report(special_rows,G/'special_control',[],False);g=sp['groups']['all/DICE24'];assert g['statuses']=={'POSITIVE_INFINITY':1,'UNDEFINED_RISK':1,'UNDEFINED_ZERO_ZERO':1} and g['missing']==1 and g['FAIL']==1
 empty=write_report([],G/'empty_control',[],False);assert empty['groups']['all/DICE24']['n']==0 and empty['groups']['all/DICE24']['pooled']['status']=='UNDEFINED_RISK' and empty['run_status']=='INCOMPLETE' and sp['run_status']=='INCOMPLETE'
 assert write_report(rows,G/'failed_control',[],failed_control=True)['run_status']=='FAILED_CONTROL'
 assert write_report(rows,G/'budget_control',[],budget_stop=True)['run_status']=='BUDGET_STOP'
 save(P/'CONTROLS.json',{'cases':receipt,'mutants':mutants,'consumer_128_blocks':{'quantiles_5_and_2':True,'pooled_and_bootstrap_exact':True},'special_statuses':special,'gate':gate});checkpoint('controls_pass')
def physical(q):
 k=q['key']; acts=k['actions'];read=k['read'] if q['id']=='K0' else k['read_global']
 for p,c in zip(q['pt'],q['S']):
  deck=k['deck'][:] if q['id']=='K0' else [k['D'][v['offset']+z] for v,start in zip(k['voices'],k['initial']) for z in v['mul'][start]]
  last=None
  for a,v in zip(p,c):
   shown=deck[:]
   if q['id']=='K0' and last is not None and shown.index(last) in read:
    u=shown.index(last);w=min(set(range(83))-set(read));shown[u],shown[w]=shown[w],shown[u]
   assert shown[read[a]]==v
   deck=[deck[z] for z in acts[a]];last=v
  assert len(p)==len(c)
 if q['id']=='K0':
  for a,tape in enumerate(k['tapes']):
   perm=list(range(83))
   for x,y in tape:perm[x],perm[y]=perm[y],perm[x]
   assert [k['S'][x] for x in perm]==acts[a]
def nullcheck(q,p):
 r=q['null_receipt']; perm=r['P'];assert sorted(perm)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=x<=100000 for x in r['attempts'])
 for i,(x,y) in enumerate(zip(p['S'],q['S'])):
  assert collections.Counter(x)==collections.Counter(y) and all(a!=b for a,b in zip(y,y[1:]))
  fork=max(next((z for z,(a,b) in enumerate(zip(x,s)) if a!=b),min(len(x),len(s))) for j,s in enumerate(p['S']) if j!=i)
  assert x[:fork+1]==y[:fork+1]
 for h in p['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[perm[v] for v in p['S'][i][start:start+h['length']]]
def regen(jobs,ids,by,tag):
 checkpoint(tag+'_before');start=time.monotonic();d=G/tag;d.mkdir(exist_ok=False);save(d/'jobs.json',[j for j in jobs if j['trial'] in ids])
 with (d/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'worker'/'worker523.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl'),str(START+LIMIT-600)],cwd=ROOT,env=os.environ,stdout=subprocess.DEVNULL,stderr=f,check=True,timeout=1800)
 packets=[json.loads(x) for x in (d/'packets.jsonl').read_text().splitlines()];assert len(packets)==4*len(ids)
 for q in packets:
  original=by[q['trial'],q['id']];assert q==original and row(q,events)==row(original,boolean)
  if q['control']:nullcheck(q,by[q['trial'],q['parent_id']])
  else:physical(q)
 sec=time.monotonic()-start;save(P/(tag.upper()+'.json'),{'trials':ids,'packets':len(packets),'complete_packets_arrays_rows_equal':True,'seconds':sec});checkpoint(tag+'_done');return sec
def authenticate():
 manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text()); pins=[]
 for name in ('main.jobs.json','main.jsonl'):
  p=SRC/'generated'/name;e=next(x for x in manifest['files'] if x['path']=='generated/'+name);assert p.stat().st_size==e['bytes'] and hashfile(p)==e['sha256'];pins.append({'name':name,'bytes':e['bytes'],'sha256':e['sha256']})
 closure=json.loads((LOCAL/'PIPELINE_INPUT_CLOSURE.json').read_text())['files'];checks=[]
 for e in closure:
  p=ROOT/e['path'];ok=p.is_file() and p.stat().st_size==e['bytes'] and hashfile(p)==e['sha256'];checks.append({'path':e['path'],'match':ok})
 assert all(x['match'] for x in checks),[x for x in checks if not x['match']]
 audit=json.loads((pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/dice24_first_event_h_census_20261030/DEPENDENCY_AUDIT.json')).read_text());worker=G/'worker';worker.mkdir(exist_ok=True);deps=[]
 for e in audit['files']:
  p=LOCAL/e['file']; assert hashfile(p)==e['sha256'];shutil.copyfile(p,worker/e['file']);deps.append({'file':e['file'],'sha256':e['sha256'],'archive_pin':e['upstream_archive_pin'],'matches_archive':e['matches_upstream_archive']})

 for n in ('worker523.cjs','source.cjs','tc109.cjs'):
  p=worker/n;v=p.read_text().replace("path.resolve(__dirname,'../..')","path.resolve(__dirname,'../../../..')")
  if n=='worker523.cjs':v=v.replace("!x.startsWith(__dirname+'/')&&!allow.has(x)","!x.startsWith(path.resolve(__dirname,'..')+'/')&&!allow.has(x)")
  p.write_text(v)
 priorpins=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/dice24_first_event_h_census_20261030/AUTHENTICATION.json').read_text())['pins'];assert all(any(e['sha256']==v['sha256'] and e['bytes']==v['bytes'] and e['path'].endswith('/'+v['name']) for e in priorpins) for v in pins)
 archpath=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/dice24_first_event_h_census_20261030/generated/main/rows.json');assert hashfile(archpath)=='ef6d13bff0a49b91034ddf877a5082b50d2fffd658dcdffd30265f1b88345717'
 jobs=json.loads((SRC/'generated/main.jobs.json').read_text());packets=[json.loads(x) for x in (SRC/'generated/main.jsonl').read_text().splitlines()];by={(q['trial'],q['id']):q for q in packets};ts=sorted({j['trial'] for j in jobs})
 assert len(ts)==128 and len(jobs)==256 and len(by)==len(packets)==512 and set(by)=={(t,a) for t in ts for a in A}
 for t in ts:
  x=by[t,'K0'];y=by[t,'DICE24'];assert (x['book'],x['language'],x['source_hash'],x['pt'])==(y['book'],y['language'],y['source_hash'],y['pt'])
  for a in A:
   q=by[t,a];assert q['stage']=='main' and [len(s) for s in q['S']]==L and q['language']==x['language'] and q['book']==x['book'] and q['control']==a.endswith('_NULL')
   if q['control']:assert q['parent_id']==a.removesuffix('_NULL')
 assert collections.Counter(by[t,'K0']['language'] for t in ts)=={'en':64,'fi':64}
 save(P/'AUTHENTICATION.json',{'pins':pins,'closure':checks,'task_worker_dependencies':deps,'blocks':128,'carriers':512,'jobs':256,'languages':{'en':64,'fi':64},'archive_difference':'block_null.cjs and worker523.cjs match 616 task copies but differ from upstream archive; 616 documents explicit FAIL reporting change.'});checkpoint('authentication_done');return jobs,by,ts
def check_all(by,ts):
 rows=[]
 for t in ts:
  for a in A:
   q=by[t,a];r=row(q,events);other=row(q,boolean)
   if r!=other:raise AssertionError((t,a,'array mismatch',next((i for i,(x,y) in enumerate(zip(r['arrays'],other['arrays'])) if x!=y),None)))
   if q['control']:nullcheck(q,by[t,q['parent_id']])
   else:physical(q)
   rows.append(r)
 return rows
def rebuild(rows,indices,base,placement=False):
 import reconstruct659
 rebuilt=reconstruct659.reconstruct(rows,indices,placement)
 save(str(base)+'.json',rebuilt)
 pathlib.Path(str(base)+'.md').write_text(reconstruct659.markdown(rebuilt))
 return rebuilt

def main():
 checkpoint('start');jobs,by,ts=authenticate();controls()
 checkpoint('pilot_before');pstart=time.monotonic();ids=[]
 for lang in ('en','fi'):ids.extend([t for t in ts if by[t,'K0']['language']==lang][:2])
 prows=check_all(by,ids);ix=make_indices(prows);write_report(prows,G/'pilot',ix);rebuild(prows,ix,G/'pilot_rebuild');assert (G/'pilot.json').read_bytes()==(G/'pilot_rebuild.json').read_bytes() and (G/'pilot.md').read_bytes()==(G/'pilot_rebuild.md').read_bytes();psec=time.monotonic()-pstart
 rg=regen(jobs,ids[:1],by,'pilot_regen');forecast=2*(32*psec+8*rg)+1200;remaining=START+LIMIT-time.time();ok=forecast<=5400 and forecast<=remaining
 save(P/'PILOT.json',{'status':'PASS' if ok else 'INCOMPLETE','trials':ids,'carriers':16,'full_count_physical_null_report_bootstrap_rebuild_seconds':psec,'one_block_regeneration_seconds':rg,'forecast_seconds':forecast,'formula':'2*(32*complete four-block pilot + 8*one-block regeneration) + 1200 seconds delivery','remaining_seconds':remaining});checkpoint('pilot_done')
 if not ok:return
 checkpoint('census_before');rows=check_all(by,ts);indices=make_indices(rows);save(G/'indices.json',indices);save(G/'rows.json',rows);synthetic=write_report(rows,G/'synthetic',indices);checkpoint('synthetic_summary_done')
 old=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/dice24_first_event_h_census_20261030/SUMMARY.json').read_text()); comparisons={}
 for a in A:
  x=synthetic['groups']['all/'+a];y=old['groups']['all/'+a]; comparisons[a]={'counts':x['counts'],'statuses':x['statuses'],'match':x['counts']==[y['counts'][k] for k in ('early_hits','early_risk','late_hits','late_risk')] and x['statuses']==y['statuses'] and x['pooled']=={'status':y['pooled']['status'],'value':y['pooled']['value']}}
 assert all(v['match'] for v in comparisons.values()),comparisons
 for key,v in synthetic['groups'].items():
  oldkey=key.replace('language/',''); y=old['groups'][oldkey]
  assert v['n']==y['n'] and v['statuses']==y['statuses'] and v['counts']==[y['counts'][k] for k in ('early_hits','early_risk','late_hits','late_risk')] and v['pooled']=={k:y['pooled'][k] for k in ('status','value')},('655 group mismatch',key)
  assert all((u is None and w is None) or (u is not None and w is not None and abs(float(Fraction(*u))-w)<1e-12) for u,w in zip(v['finite_quantiles'],y['finite_quantiles'])),('655 quantile mismatch',key)
 arch=json.loads(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/dice24_first_event_h_census_20261030/generated/main/rows.json').read_text());oldrows={(r['trial'],r['id']):r for r in arch}
 for r in rows:
  oldr=oldrows[r['trial'],r['arm']];z=oldr['arrays']
  for name,our in zip(('opportunity','recurrent','risk','hit'),r['arrays']):
   for lag,(x,y) in enumerate(zip(our,z[name]),1):
    if x!=y:raise AssertionError(('655 discrepancy',r['trial'],r['arm'],name,lag,x,y))
  assert r['H']=={k:oldr['h'][k] for k in ('status','value')},('655 status discrepancy',r['trial'],r['arm'],r['H'],oldr['h'])
 summary=write_report(rows,P/'SUMMARY',indices,True)
 for key,v in summary['groups'].items():
  y=old['groups'][key.replace('language/','')];assert (v['at_or_above'],v['defined'])==(y['at_or_above'],y['defined']),('655 placement mismatch',key)
 for pair,c in summary['contrasts'].items():
  y=old['paired']['all/'+pair];assert {k.replace('/',' / '):v for k,v in c['status_pairs'].items()}==y['status_pairs'] and c['complete_finite_n']==y['point']['finite_complete']
  for k,i in [('early',0),('late',1)]:assert abs(float(Fraction(*c['pooled_hazard_difference'][i]))-y['point'][k])<1e-14
  assert abs(float(Fraction(*c['finite_H_difference_mean']))-y['point']['finite_H'])<1e-12
 checkpoint('placement_done')
 rebuilt=rebuild(rows,json.loads((G/'indices.json').read_text()),G/'rebuild',True);assert summary==rebuilt and (P/'SUMMARY.md').read_bytes()==(G/'rebuild.md').read_bytes();save(P/'REBUILD.json',{'rows':512,'dual_arrays_and_statuses':True,'own_summary_and_markdown_rebuilt':True,'bootstrap_indices_replayed':True,'physical_originals':256,'null_constraint_checks':256,'655_global_comparison':comparisons,'655_all_arrays_and_statuses':512});checkpoint('rebuild_done')
 ids=[]
 for lang in ('en','fi'):ids.extend([t for t in ts if by[t,'K0']['language']==lang][:4])
 regen(jobs,ids,by,'validation_regen');checkpoint('validation_done')
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append({'path':str(p.relative_to(P)),'bytes':p.stat().st_size,'sha256':hashfile(p)})
 save(P/'GENERATED_MANIFEST.json',{'files':files});checkpoint('manifest_done')
if __name__=='__main__':main()
