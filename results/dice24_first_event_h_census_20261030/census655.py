import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,hashlib,time,datetime,pathlib,random,collections,itertools,math,subprocess,shutil
from fractions import Fraction
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parents[1]; G=P/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030'); START=float(os.environ['CENSUS655_START']); LIMIT=7200
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000',PYTHONDONTWRITEBYTECODE='1')
ARMS=('DICE24','K0','DICE24_NULL','K0_NULL'); L=[98,102,117,101,136,123,118,119,113]
def clock(stage):
 t=time.time();x={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':t-START};print(x,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 if t-START>=LIMIT:raise TimeoutError(stage)
def save(p,x):
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def loadlines(p):return [json.loads(s) for s in p.read_text().splitlines() if s]
def scan(b, fault=None):
 risk=[0]*64; hit=[0]*64; recurrent=[0]*64; opp=[0]*64
 for i,j in itertools.combinations(range(9),2):
  a,c=b[i],b[j];n=min(len(a),len(c));d=next((x for x in range(n) if a[x]!=c[x]),None)
  if d is None or d==0:continue
  if fault=='shift':d+=1
  alive=True
  for lag in range(1,65):
   pos=d+lag
   if pos>=n:break
   same=a[pos]==c[pos];opp[lag-1]+=1;recurrent[lag-1]+=same
   if alive or fault=='risk':risk[lag-1]+=1;hit[lag-1]+=same
   if same:alive=False
 if fault=='recurrent':hit=recurrent[:]
 if fault=='144':risk=[36]*8+risk[8:]
 return dict(risk=risk,hit=hit,recurrent=recurrent,opportunity=opp)
def survival(b):
 out={k:[0]*64 for k in ['risk','hit','recurrent','opportunity']}
 for a,c in itertools.combinations(b,2):
  eq=[x==y for x,y in zip(a,c)];unequal=[k for k,x in enumerate(eq) if not x]
  if not unequal or unequal[0]==0:continue
  seq=eq[unequal[0]+1:unequal[0]+65];first=next((k for k,x in enumerate(seq) if x),None)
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
  f=Fraction(lh*er,lr*eh);s='FINITE';v=[f.numerator,f.denominator]
 return dict(early_hits=eh,early_risk=er,late_hits=lh,late_risk=lr,status=s,value=v)
def num(h):return h['value'][0]/h['value'][1] if h['status']=='FINITE' else None
def threshold(h):return None if h['status'].startswith('UNDEFINED') else h['status']=='POSITIVE_INFINITY' or h['value'][0]*124>=175*h['value'][1]
def quant(v):
 v=sorted(v);return [v[max(0,math.ceil(len(v)*p)-1)] for p in (.025,.5,.975)] if v else None
def rec(q,engine=scan):
 if q.get('FAIL') or q.get('status')=='MISSING':return {k:q[k] for k in ('trial','id','language','book')}|{'status':'FAIL' if q.get('FAIL') else 'MISSING'}
 a=engine(q['S']);return {k:q[k] for k in ('trial','id','language','book')}|{'status':'OK','arrays':a,'h':hstat(a)}
def report(rows,B=1000,placement=False):
 by={(r['trial'],r['id']):r for r in rows};assert len(by)==len(rows);ts=sorted(set(r['trial'] for r in rows));out={'groups':{},'paired':{}}
 scopes=['all','en','fi']+['book/'+l+'/'+str(b) for l,b in sorted({(r['language'],r['book']['id']) for r in rows})]
 def inside(r,scope):
  if scope=='all':return True
  if scope in ('en','fi'):return r['language']==scope
  _,l,b=scope.split('/');return r['language']==l and str(r['book']['id'])==b
 for lang in scopes:
  for arm in ARMS:
   g=[r for r in rows if r['id']==arm and inside(r,lang)];ok=[r for r in g if r['status']=='OK'];hs=[r['h'] for r in ok];cnt={k:sum(h[k] for h in hs) for k in ('early_hits','early_risk','late_hits','late_risk')};pool=hstat({'hit':[cnt['early_hits'],0,0,0,cnt['late_hits'],0,0,0],'risk':[cnt['early_risk'],0,0,0,cnt['late_risk'],0,0,0]});v={'n':len(g),'missing':sum(r['status']=='MISSING' for r in g),'FAIL':sum(r['status']=='FAIL' for r in g),'counts':cnt,'statuses':dict(collections.Counter(h['status'] for h in hs)),'finite_quantiles':quant([num(h) for h in hs if num(h) is not None]),'pooled':pool}
   if placement:v['at_or_above']=sum(threshold(h) is True for h in hs);v['defined']=sum(threshold(h) is not None for h in hs)
   out['groups'][lang+'/'+arm]=v
 for lang in scopes:
  for a,b in [('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0')]:
   ids=[t for t in ts if (t,a) in by and (t,b) in by and inside(by[t,a],lang)];strata=collections.defaultdict(list)
   for t in ids:strata[(by[t,a]['language'],str(by[t,a]['book']['id']))].append(t)
   def calc(sample):
    pairs=[(by[t,a]['h'],by[t,b]['h']) for t in sample if by[t,a]['status']==by[t,b]['status']=='OK'];z={}
    for tag in ('early','late'):
     ar=sum(x[tag+'_risk'] for x,y in pairs);br=sum(y[tag+'_risk'] for x,y in pairs);z[tag]=sum(x[tag+'_hits'] for x,y in pairs)/ar-sum(y[tag+'_hits'] for x,y in pairs)/br if ar and br else None
    dif=[num(x)-num(y) for x,y in pairs if num(x) is not None and num(y) is not None];z['finite_H']=sum(dif)/len(dif) if dif else None;z['finite_complete']=len(dif);return z
   rng=random.Random(6552026);vals={k:[] for k in ('early','late','finite_H')};undef=collections.Counter();denoms=[]
   for _ in range(B):
    c=calc([rng.choice(s) for s in strata.values() for __ in s]);denoms.append(c['finite_complete'])
    for k in vals:
     if c[k] is None:undef[k]+=1
     else:vals[k].append(c[k])
   pairs=[(by[t,a]['h'],by[t,b]['h']) for t in ids if by[t,a]['status']==by[t,b]['status']=='OK'];z={'n':len(ids),'complete':len(pairs),'point':calc(ids),'bootstrap_95':{k:(quant(v)[::2] if v else None) for k,v in vals.items()},'undefined_replicates':{k:undef[k] for k in vals},'finite_complete_denominators':dict(sorted(collections.Counter(denoms).items())),'status_pairs':dict(collections.Counter(x['status']+' / '+y['status'] for x,y in pairs)),'replicates':B,'seed':6552026}
   if placement:z['threshold_pairs']=dict(collections.Counter(str(threshold(x))+' / '+str(threshold(y)) for x,y in pairs))
   out['paired'][lang+'/'+a+'-'+b]=z
 return out
def writer(rows,base,B=1000,failed=False,placement=False):
 if failed:save(base.with_suffix('.json'),{'status':'FAILED_CONTROL'});base.with_suffix('.md').write_text('FAILED_CONTROL\n');return None
 s=report(rows,B,placement);save(base.with_suffix('.json'),s)
 lines=['| Group | n | early hits/risk | late hits/risk | finite H quantiles | statuses | pooled H | placement |','|---|---:|---:|---:|---|---|---|---|']
 for k,z in s['groups'].items():
  c=z['counts'];lines.append(f"| {k} | {z['n']} | {c['early_hits']}/{c['early_risk']} | {c['late_hits']}/{c['late_risk']} | {z['finite_quantiles']} | {z['statuses']} | {z['pooled']['status']} {z['pooled']['value']} | {z.get('at_or_above','-')}/{z.get('defined','-')} |")
 lines+=['','| Contrast | n | pooled hazard differences early, late | finite H difference | status pairs |','|---|---:|---|---|---|']
 for k,z in s['paired'].items():lines.append(f"| {k} | {z['n']} | {z['point']['early']}, {z['point']['late']} | {z['point']['finite_H']} | {z['status_pairs']} |")
 base.with_suffix('.md').write_text('\n'.join(lines)+'\n');return s
def fixture(spec):
 b=[[100000*j+i for i in range(80)] for j in range(9)]
 for (i,j),events,length in spec:
  b[j][0]=b[i][0]
  for lag in events:b[j][1+lag]=b[i][1+lag]
  b[j]=b[j][:length]
 return b
def expected(spec):
 out={k:[0]*64 for k in ('risk','hit','recurrent','opportunity')}
 for _,events,length in spec:
  for lag in range(1,min(64,length-2)+1):
   out['opportunity'][lag-1]+=1;out['recurrent'][lag-1]+=int(lag in events)
   if not events or lag<=min(events):out['risk'][lag-1]+=1
   if events and lag==min(events):out['hit'][lag-1]+=1
 return out
def controls():
 clock('controls_before')
 cases={'first1_5':[((0,1),[1],80),((2,3),[5],80)],'repeat':[((0,1),[2,5],80)],'boundaries':[((0,1),[4,5,8,64],80)],'lag8':[((0,1),[8],80)],'lag64':[((0,1),[64],80)],'censor':[((0,1),[5],7)],'none':[((0,1),[],80)],'zero':[((0,1),[1],80),((2,3),[],80)],'infinity':[((0,1),[5],80),((2,3),[],80)]}
 save(G/'fixtures.json',cases);save(G/'fixture_packets.json',{name:fixture(spec) for name,spec in cases.items()});packets=json.loads((G/'fixture_packets.json').read_text())
 for name,spec in cases.items():
  b=packets[name];eligible=[]
  for i,j in itertools.combinations(range(9),2):
   d=next((k for k,(x,y) in enumerate(zip(b[i],b[j])) if x!=y),None)
   if d is not None and d>0:eligible.append((i,j))
  assert eligible==[s[0] for s in spec];assert scan(b)==survival(b)==expected(spec),name
 h=hstat(scan(fixture(cases['first1_5'])));assert (h['early_hits'],h['early_risk'],h['late_hits'],h['late_risk'],h['value'])==(1,5,1,1,[5,1])
 h2=hstat(scan(fixture(cases['repeat'])));assert (h2['early_hits'],h2['early_risk'],h2['late_risk'],h2['status'])==(1,2,0,'UNDEFINED_RISK')
 assert hstat(scan(fixture(cases['none'])))['status']=='UNDEFINED_ZERO_ZERO';assert hstat(scan(fixture(cases['zero'])))['value']==[0,1];assert hstat(scan(fixture(cases['infinity'])))['status']=='POSITIVE_INFINITY'
 b=fixture([]);b[1]=b[0][:];assert scan(b)==survival(b)==expected([])
 faults={f:any(scan(fixture(s),f)!=expected(s) for s in cases.values()) for f in ('recurrent','risk','shift','144')};assert all(faults.values())
 rows=[]
 for t in range(128):
  for arm in ARMS:
   spec=cases['first1_5'] if arm=='DICE24' else cases['infinity'] if arm=='DICE24_NULL' else cases['zero'];q={'trial':t,'id':arm,'language':'en' if t<64 else 'fi','book':{'id':t%4},'S':fixture(spec)};rows.append(rec(json.loads(json.dumps(q))))
 s=writer(rows,G/'fixture_report',B=100);assert s['groups']['all/DICE24']['statuses']=={'FINITE':128} and s['groups']['all/DICE24']['finite_quantiles']==[5,5,5] and s['groups']['all/DICE24_NULL']['statuses']=={'POSITIVE_INFINITY':128} and s['groups']['all/K0']['finite_quantiles']==[0,0,0];assert s['paired']['all/DICE24-K0']['point']['early']==0 and s['paired']['all/DICE24-K0']['point']['late']>0 and s['paired']['all/DICE24-K0']['point']['finite_H']==5 and s['paired']['all/DICE24-K0']['bootstrap_95']['finite_H']==[5,5]
 assert 'POSITIVE_INFINITY' in (G/'fixture_report.md').read_text()
 fail=[dict(rows[0],status='FAIL'),dict(rows[1],status='MISSING'),rows[2],rows[3]];s=writer(fail,G/'failure_fixture',10);assert sum(z['FAIL']+z['missing'] for k,z in s['groups'].items() if k.startswith('all/'))==2
 extra=[]
 for i,name in enumerate(('repeat','none')):
  extra.append(rec({'trial':1000+i,'id':'K0','language':'en','book':{'id':0},'S':packets[name]}))
 u=writer(extra,G/'undefined_fixture',10);assert u['groups']['all/K0']['statuses']=={'UNDEFINED_RISK':1,'UNDEFINED_ZERO_ZERO':1};assert 'UNDEFINED_RISK' in (G/'undefined_fixture.md').read_text()
 writer([],G/'empty_fixture',10);writer(rows,G/'failed_control',10,failed=True);assert json.loads((G/'failed_control.json').read_text())['status']=='FAILED_CONTROL'
 assert runtime_status(5401,7000)=='UNPOWERED_RUNTIME' and runtime_status(1000,900)=='UNPOWERED_RUNTIME' and runtime_status(1000,2000)=='PASS'
 save(P/'CONTROLS.json',{'status':'PASS','fixtures':list(cases)+['identical','zero_prefix'],'independently_enumerated_eligible_pairs_and_expected_arrays':True,'mutants_rejected':faults,'first_1_5':h,'repeat_2_5':h2,'writer_parser_128_balanced_blocks_language_book_strata_and_known_shift':True,'missing_FAIL_undefined_empty_FAILED_CONTROL_runtime_stop':True,'sensitivity':'deterministic instrument; not family-separation power'})
 clock('controls_checkpoint')
def physical(q):
 k=q['key']
 def inv(p):
  z=[0]*len(p)
  for i,x in enumerate(p):z[x]=i
  return z
 for pt,ct in zip(q['pt'],q['S']):
  deck=k['deck'] if q['id']=='K0' else [k['D'][g['offset']+i] for g,start in zip(k['voices'],k['initial']) for i in g['mul'][start]]
  pos=inv(deck);acts=[inv(x) for x in k['actions']];read=k['read'] if q['id']=='K0' else k['read_global'];spare=min(set(range(83))-set(read)) if q['id']=='K0' else None;last=None
  for a,c in zip(pt,ct):
   site=pos[c]
   if q['id']=='K0' and last is not None and pos[last] in read:
    site=spare if site==pos[last] else pos[last] if site==spare else site
   assert read[a]==site and read.index(site)==a
   pos=[acts[a][x] for x in pos];last=c
  assert len(pt)==len(ct)
def nullcheck(q,p):
 r=q['null_receipt'];P0=r['P'];assert sorted(P0)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=n<=100000 for n in r['attempts'])
 for i,(a,b) in enumerate(zip(p['S'],q['S'])):
  assert collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
  opening=max(next((k for k,(x,y) in enumerate(zip(a,s)) if x!=y),min(len(a),len(s))) for j,s in enumerate(p['S']) if i!=j);assert a[:opening+1]==b[:opening+1]
 for h in p['H']:
  for i,x in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][x:x+h['length']]==[P0[v] for v in p['S'][i][x:x+h['length']]]
def auth():
 clock('authentication_before');m=json.loads((SRC/'GENERATED_MANIFEST.json').read_text());pins=[]
 for name in ('main.jobs.json','main.jsonl'):
  p=SRC/'generated'/name;e=next(x for x in m['files'] if x['path']=='generated/'+name);assert p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];dst=G/'inputs'/name;dst.parent.mkdir(exist_ok=True);shutil.copyfile(p,dst);pins.append({'path':str(p),'bytes':e['bytes'],'sha256':e['sha256']})
 closure=json.loads((SRC/'PIPELINE_INPUT_CLOSURE.json').read_text())['files'];checks=[]
 for e in closure:
  p=ROOT/e['path'];ok=p.is_file() and p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];checks.append({'path':e['path'],'match':ok})
  if ok:
   dst=G/'dependencies'/e['path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
 assert all(x['match'] for x in checks)
 jobs=json.loads((G/'inputs/main.jobs.json').read_text());packets=loadlines(G/'inputs/main.jsonl');by={(q['trial'],q['id']):q for q in packets};ts=sorted({x['trial'] for x in jobs});assert len(jobs)==256 and len(ts)==128 and len(by)==len(packets)==512 and set(by)=={(t,a) for t in ts for a in ARMS}
 prior={x['trial']:x for x in json.loads((ROOT/'results/dice24_repeat_map_size_census_20261030/AUTHENTICATION.json').read_text())['blocks']};old={(x['trial'],x['id']):x for x in json.loads((ROOT/'results/dice24_five_six_floor_fresh_20261030/ROWS.json').read_text())};assert set(old)==set(by)
 blocks=[]
 for t in ts:
  x=by[t,'K0'];y=by[t,'DICE24'];assert x['book']==y['book'] and x['language']==y['language'] and x['source_hash']==y['source_hash'] and x['pt']==y['pt'];p=prior[t];assert (x['book'],x['language'],x['source_hash'])==(p['book'],p['language'],p['source_hash'])
  for a in ARMS:
   q=by[t,a];z=old[t,a];assert (q['book'],q['language'])==(z['book'],z['language']) and q['stage']=='main' and list(map(len,q['S']))==L and p['arms'][a]=='OK';assert bool(q['control'])==a.endswith('_NULL')
   if q['control']:assert q['parent_id']==a.removesuffix('_NULL')
  blocks.append({'trial':t,'language':x['language'],'book':x['book'],'source_hash':x['source_hash'],'arms':list(ARMS)})
 assert collections.Counter(x['language'] for x in blocks)=={'en':64,'fi':64};save(P/'AUTHENTICATION.json',{'pins':pins,'closure':checks,'blocks':blocks,'missing':0,'FAIL':0,'matched_616_643':True,'ledger_search':'No identical completed DICE24 first-event H census in IDEAS/map.'});clock('authentication_checkpoint');return jobs,by,ts,old
def verify_archived(a,z):
 bins=[(0,4),(4,8),(8,16),(16,32),(32,64)];assert [sum(a['recurrent'][i:j]) for i,j in bins]==z['counts'] and [sum(a['opportunity'][i:j]) for i,j in bins]==z['opportunities']
def regen(jobs,ids,by,tag):
 clock(tag+'_before');t0=time.monotonic();d=G/tag;d.mkdir(exist_ok=False);save(d/'jobs.json',[x for x in jobs if x['trial'] in ids])
 with (d/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl'),str(START+LIMIT-600)],cwd=ROOT,env=os.environ,stdout=subprocess.DEVNULL,stderr=f,check=True,timeout=1800)
 q=loadlines(d/'packets.jsonl');assert len(q)==4*len(ids)
 for x in q:
  assert x==by[x['trial'],x['id']];assert scan(x['S'])==survival(x['S'])
  if x['control']:nullcheck(x,by[x['trial'],x['parent_id']])
  else:physical(x)
 dt=time.monotonic()-t0;save(P/(tag.upper()+'.json'),{'trials':ids,'packets':len(q),'exact_packet_array_match':True,'inverse_location_original_and_null_checks':True,'seconds':dt});clock(tag+'_checkpoint');return dt
def runtime_status(forecast,remaining):return 'PASS' if forecast<=5400 and forecast<=remaining else 'UNPOWERED_RUNTIME'
def main():
 clock('start');jobs,by,ts,old=auth();controls();clock('pilot_before');t0=time.monotonic();ids=[]
 for lang in ('en','fi'):ids+=sorted(t for t in ts if by[t,'K0']['language']==lang)[:2]
 rows=[]
 for t in ids:
  for arm in ARMS:
   q=by[t,arm];a=scan(q['S']);assert a==survival(q['S']);verify_archived(a,old[t,arm]);nullcheck(q,by[t,q['parent_id']]) if q['control'] else physical(q);rows.append(rec(q))
 writer(rows,G/'pilot');writer([rec(by[t,a],survival) for t in ids for a in ARMS],G/'pilot_rebuild');assert (G/'pilot.json').read_bytes()==(G/'pilot_rebuild.json').read_bytes() and (G/'pilot.md').read_bytes()==(G/'pilot_rebuild.md').read_bytes();pilotsec=time.monotonic()-t0
 regen_sec=regen(jobs,ids[:1],by,'pilot_regen');forecast=2*(pilotsec*32+regen_sec*8)+1200;remaining=START+LIMIT-time.time();status=runtime_status(forecast,remaining);save(P/'PILOT.json',{'status':status,'trials':ids,'carriers':16,'full_pilot_count_report_bootstrap_rebuild_seconds':pilotsec,'seed_regeneration_one_block_seconds':regen_sec,'forecast_seconds':forecast,'formula':'2*(32*complete pilot + 8*one-block regeneration) + 1200 delivery','remaining_seconds':remaining,'all_64_arrays_equal_and_recurrent_bins_match_616':True,'originals_physically_replayed_and_nulls_checked':True});clock('pilot_checkpoint')
 if status!='PASS':return
 clock('census_before');rows=[rec(by[t,a]) for t in ts for a in ARMS];save(G/'main/rows.json',rows);writer(rows,G/'main/synthetic');clock('synthetic_summary_checkpoint')
 writer(rows,P/'SUMMARY',placement=True);clock('placement_checkpoint')
 clock('rebuild_before');d=G/'rebuild';d.mkdir(exist_ok=False);rebuilt=[]
 for t in ts:
  for a in ARMS:
   q=by[t,a];z=rec(q,survival);verify_archived(z['arrays'],old[t,a]);rebuilt.append(z)
 assert rebuilt==rows;save(d/'rows.json',rebuilt);writer(rebuilt,d/'SUMMARY',placement=True)
 assert (G/'main/rows.json').read_bytes()==(d/'rows.json').read_bytes() and (P/'SUMMARY.json').read_bytes()==(d/'SUMMARY.json').read_bytes() and (P/'SUMMARY.md').read_bytes()==(d/'SUMMARY.md').read_bytes();save(P/'REBUILD.json',{'carriers':len(rows),'all_four_64_lag_arrays_equal':True,'recurrent_binned_totals_match_616':True,'empty_owned_storage':True,'canonical_rows_json_markdown_bootstraps_match':True});clock('rebuild_checkpoint')
 ids=[]
 for lang in ('en','fi'):ids+=sorted(t for t in ts if by[t,'K0']['language']==lang)[:4]
 regen(jobs,ids,by,'validation_regen');clock('manifest_before');files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append({'path':str(p.relative_to(P)),'bytes':p.stat().st_size,'sha256':sha(p)})
 save(P/'GENERATED_MANIFEST.json',{'files':files,'bytes':sum(x['bytes'] for x in files)});clock('manifest_checkpoint')
if __name__=='__main__':main()
