import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
os.environ.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='582000000')
import pathlib,sys,json,time,subprocess,collections,itertools,random,statistics,hashlib
import instrument639 as M
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'; os.environ.update(NOITA_DATA_ROOT=str(ROOT),TMPDIR=str(G),XDG_CACHE_HOME=str(G))
def save(n,v):M.save(D/n,v)
def ids(base,n):
 en=[];fi=[];t=base
 while len(en)<n or len(fi)<n:
  a=en if t%9<3 else fi
  if len(a)<n:a.append(t)
  t+=1
 return sorted(en+fi)
def rows(p):return M.read(p)
def score(q):
 h,o=M.windows(q['S']);z=M.structure(q['S'],q['H']);z.update(lag_counts=h,opportunities=o,id=q['id'],trial=q['trial'],language=q['language'],book=q['book'],doubles=sum(a==b for s in q['S'] for a,b in zip(s,s[1:])))
 z.update(M.predicate(z));z['C']=z['C'] and z['doubles']==0
 return z
def stats(rs):
 valid=[r for r in rs if r['A'] is not None and r['D'] is not None];n=len(valid);tab=[[sum(r['A']==a and r['D']==d for r in valid) for d in (False,True)] for a in (False,True)];a,b=tab[0];c,d=tab[1]
 return dict(n=n,unavailable=len(rs)-n,table=tab,covariance=d/n-((c+d)/n)*((b+d)/n) if n else None,conditional_D_given_A_difference=d/(c+d)-b/(a+b) if c+d and a+b else None,conditional_D_given_A=[b/(a+b) if a+b else None,d/(c+d) if c+d else None],odds_ratio=a*d/(b*c) if b*c else None)
def binary_table(rs,x,y):
 v=[r for r in rs if r[x] is not None and r[y] is not None]; n=len(v); tab=[[sum(r[x]==a and r[y]==b for r in v) for b in (False,True)] for a in (False,True)];a,b=tab[0];c,d=tab[1]
 return dict(table=tab,n=n,unavailable=len(rs)-n,covariance=d/n-(c+d)*(b+d)/n**2 if n else None,conditional_difference=d/(c+d)-b/(a+b) if c+d and a+b else None,odds_ratio=a*d/(b*c) if b*c else None)
def summary(rs):
 n=len(rs);j=sum(r['J'] for r in rs);r=sum(r['R'] for r in rs);c=sum(r['C'] for r in rs)
 pats={''.join(str(int(b)) for b in bits):sum(tuple(x[k] for k in ('B','A','D'))==bits for x in rs) for bits in itertools.product((False,True),repeat=3)}
 jr=[x for x in rs if x['J']];jp={''.join(str(int(b)) for b in bits):sum(tuple(x[k] for k in ('B','A','D'))==bits for x in jr) for bits in itertools.product((False,True),repeat=3)}
 t={k:binary_table(rs,'J',k) for k in ('B','A','D','R')};q=t['R']
 return dict(n=n,J=j,R=r,C=c,C_given_J=c/j if j else None,J_given_R=c/r if r else None,covariance=q['covariance'],odds_ratio=q['odds_ratio'],patterns=pats,patterns_given_J=jp,pattern_unavailable=n-sum(pats.values()),pattern_given_J_unavailable=j-sum(jp.values()),tables=t)
def report(rs):
 result={}
 for arm in ('K0','LF4_TC6'):
  for lang in ('all','en','fi'):
   r=[x for x in rs if x['id']==arm and (lang=='all' or x['language']==lang)]
   sub=summary(r);sub['AD']=stats(r);sub['AD_given_J']=stats([x for x in r if x['J']]);sub['books']=dict(collections.Counter(str(x['book']['id']) for x in r));sub['doubles']=sum(x['doubles'] for x in r)
   sub['distributions']={k:sorted(v for x in r if (v:=fun(x)) is not None) for k,fun in {'S2':lambda x:x['S2'],'E8':lambda x:sum(x['lag_counts'][:8])/x['S2'] if x['S2'] else None,'occupancy1_4':lambda x:sum(x['lag_counts'][:4])/sum(x['opportunities'][:4]) if sum(x['opportunities'][:4]) else None,'occupancy5_8':lambda x:sum(x['lag_counts'][4:8])/sum(x['opportunities'][4:8]) if sum(x['opportunities'][4:8]) else None,'offset':lambda x:x['max_offsets']}.items()}
   result[arm+' / '+lang]=sub
 return result
def write_report(rs,dest,status='PASS',boots=True):
 dest.mkdir(parents=True,exist_ok=True);data=report(rs);(dest/'tables.json').write_text(json.dumps(dict(status=status,groups=data),sort_keys=True,indent=2,allow_nan=False)+'\n');(dest/'tables.md').write_text(('FAILED_CONTROL\n' if status!='PASS' else M.writer(data)))
 if not boots:return
 by={(r['trial'],r['id']):r for r in rs};strata=collections.defaultdict(list)
 for r in rs:
  if r['id']=='K0':strata[(r['language'],str(r['book']['id']))].append(r['trial'])
 rng=random.Random(639400000);vals=collections.defaultdict(list);undefined=collections.Counter()
 expected=[arm+'/'+scope+'/'+k for arm in ('K0','LF4_TC6') for scope in ('all','J') for k in ('covariance','conditional_D_given_A_difference','odds_ratio')]+['paired/'+k for k in ('J','R','C')]
 for _ in range(2000):
  ts=[rng.choice(v) for v in strata.values() for i in v]
  for arm in ('K0','LF4_TC6'):
   for scope in ('all','J'):
    rr=[by[t,arm] for t in ts if scope=='all' or by[t,arm]['J']];s=stats(rr)
    for k in ('covariance','conditional_D_given_A_difference','odds_ratio'):
     name=arm+'/'+scope+'/'+k;v=s[k]
     if v is None:undefined[name]+=1
     else:vals[name].append(v)
  for k in ('J','R','C'):
   name='paired/'+k
   if ts:vals[name].append(sum(int(by[t,'LF4_TC6'][k])-int(by[t,'K0'][k]) for t in ts)/len(ts))
   else:undefined[name]+=1
 out={}
 for k in expected:
  a=sorted(vals[k]);out[k]=dict(valid=len(a),undefined=undefined[k],interval95=[a[int(.025*(len(a)-1))],a[int(.975*(len(a)-1))]] if a else None)
 (dest/'bootstrap.json').write_text(json.dumps(dict(seed=639400000,replicates=2000,strata={str(k):len(v) for k,v in strata.items()},metrics=out),indent=2,sort_keys=True)+'\n')
def generate(stage,ts,out):
 out.mkdir(parents=True,exist_ok=False);(out/'jobs.json').write_text(json.dumps(dict(trials=ts,stage=stage))+'\n');start=time.monotonic()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'generate597.cjs'),str(out/'jobs.json'),str(out/'packets.jsonl')],cwd=ROOT,env=os.environ,check=True,stdout=subprocess.DEVNULL,stderr=(out/'worker.log').open('w'));return time.monotonic()-start
def validate(qs,rs,slow=True):
 for q,r in zip(qs,rs):
  assert M.windows2(q['S'])==(r['lag_counts'],r['opportunities']);M.physical(q)
  if slow:assert score(q)==r

def fixtures():
 M.clock('instrument_before');base=dict(passages=18,extras=13,max_offsets=4,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,lag_counts=[0]*64,opportunities=[36]*64,doubles=0)
 rr=[]
 for B,A,L,J in itertools.product((False,True),repeat=4):
  z=dict(base);h=[0]*64;h[0]=6 if A else 7;h[4]=8 if L else 7;h[8]=(45 if B else 44)-h[0]-h[4];z.update(lag_counts=h,triangle_failures=0 if J else 1,id='K0',trial=len(rr),language='en',book={'id':1});z.update(M.predicate(z));assert (z['B'],z['A'],z['D'],z['J'])==(B,A,L,J);rr.append(z)
 for x,expected in [([32,32,32,32],0),([64,0,0,64],.25),([0,64,64,0],-.25)]:
  v=[dict(A=a,D=b) for (a,b),n in zip(itertools.product((False,True),repeat=2),x) for _ in range(n)];z=stats(v);assert z['covariance']==expected and z['conditional_D_given_A']==([.5,.5] if expected==0 else [0.,1.] if expected>0 else [1.,0.])
 # Explicit observed prefix, mismatch, repeated returns, truncation and no observed mismatch.
 a=[[0,1,2,3,4,5],[0,9,2,3,8,5]];h,o=M.windows(a);assert h[:5]==[1,1,0,1,0] and o[:5]==[1,1,1,1,0] and M.windows2(a)==(h,o)
 assert M.windows([[0,1],[2,1]])==([0]*64,[0]*64);assert M.windows([[0,1],[0,1]])==([0]*64,[0]*64)
 z=dict(base,opportunities=[0]*64);assert M.predicate(z)['A'] is None and M.predicate(z)['D'] is None and not M.predicate(z)['R']
 # Mutation implementations must be detected on discriminating cases.
 wronglag=[int(a[0][1+k]==a[1][1+k]) for k in range(4)];first=[int(x and not any(h[:i])) for i,x in enumerate(h[:4])];assert wronglag!=h[:4] and first!=h[:4]
 z=dict(base);z['lag_counts']=[6,0,0,0,8,0,0,0,31]+[0]*55;assert M.predicate(z)['A'] and M.predicate(z)['D'];z['lag_counts'][0]=7;assert not M.predicate(z)['A'];assert 144*7>=6*144
 z['lag_counts'][4]=7;assert not M.predicate(z)['D'];assert 144*7<=8*144
 # Each real mutant is checked against independently enumerated expected arrays.
 def wrong_lag(S):
  a,b=S;d=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y);return [int(a[d+k]==b[d+k]) for k in range(4)]
 def first_only(S):
  h,o=M.windows(S);found=False;out=[]
  for x in h[:4]:out.append(int(bool(x) and not found));found=found or bool(x)
  return out
 def checker(fn,S,expected):return fn(S)==expected
 assert not checker(wrong_lag,a,[1,1,0,1]) and not checker(first_only,a,[1,1,0,1])
 def reversed_gate(h,o):return 144*h>=6*o
 assert reversed_gate(7,144)!=False and reversed_gate(5,144)!=True
 # Complete nine-body paired fixture, parsed and passed through canonical discovery.
 body0=[0,1,2,3,4,5,6,7,8,9,10,11]; body1=[0,20,2,3,24,5,26,27,28,29,30,31]
 base9=[body0,body1]+[[i]+[40+i,50+i]*5 for i in range(2,9)];other=[x[:] for x in base9];other[1][2]=22;other[1][5]=25
 fixture=G/'nine_inputs.json';fixture.write_text(json.dumps([base9,other]));output=G/'nine_discovered.json'
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'discover639.cjs'),str(fixture),str(output)],check=True,cwd=ROOT,env=os.environ)
 packets=json.loads(output.read_text());v=[]
 for idx,q in enumerate(packets):
  q.update(id=('K0','LF4_TC6')[idx],trial=1,language='en',book={'id':1});v.append(score(q))
 assert v[0]['lag_counts'][:4]==[1,1,0,1] and v[1]['lag_counts'][:4]==[0,1,0,0] and v[0]['opportunities'][:4]==[1,1,1,1]
 write_report(v,G/'fixture_nine')
 # Missing opportunities and empty data must survive the actual JSON/Markdown/bootstrap writer.
 missing=dict(rr[0],A=None,D=None);missing.update(id='K0',trial=777);missing2=dict(missing,id='LF4_TC6');write_report([missing,missing2],G/'fixture_missing');mm=json.loads((G/'fixture_missing/tables.json').read_text());assert mm['groups']['K0 / all']['pattern_unavailable']==1
 pairs=rr+[dict(z,id='LF4_TC6') for z in rr]
 f=G/'fixture_writer';write_report(pairs,f);write_report([],G/'fixture_empty');write_report(pairs,G/'fixture_failed',status='FAILED_CONTROL');assert 'FAILED_CONTROL' in (G/'fixture_failed/tables.md').read_text()
 save('INSTRUMENT_CONTROLS.json',dict(status='PASS',patterns=16,association_tables='pass',raw_boundary='pass',mutations='wrong lag, first return and reversed inequalities detected',writer='patterns, empty, missing, undefined, FAILED_CONTROL and nine-body discovery fixture',nine_body_early_hits=[[1,1,0,1],[0,1,0,0]]))
 M.clock('instrument_checkpoint')
def cohort(stage,ts):
 M.clock(stage+'_before');g=G/stage;tgen=generate(stage,ts,g);q=rows(g/'packets.jsonl');assert len(q)==2*len(ts)
 by={(x['trial'],x['id']):x for x in q};assert len(by)==len(q)
 for t in ts:
  a,b=by[t,'K0'],by[t,'LF4_TC6'];assert a['pt']==b['pt'] and a['book']==b['book'] and a['language']==b['language']
  for k in ('deck','read','S','core_pairs'):assert a['key'][k]==b['key'][k]
 start=time.monotonic();r=[score(x) for x in q];count=time.monotonic()-start
 assert all(x['doubles']==0 for x in r)
 (g/'rows.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in r))
 start=time.monotonic();write_report(r,g/'tables');reporting=time.monotonic()-start
 M.clock(stage+'_checkpoint');return q,r,dict(generation=tgen,count=count,report=reporting)
def regeneration(ts,q,stage):
 start=time.monotonic();dest=G/(stage+'_regenerated');generate(stage,ts,dest);fresh=rows(dest/'packets.jsonl');old={(x['trial'],x['id']):x for x in q};assert all(x==old[x['trial'],x['id']] for x in fresh)
 rr=[score(x) for x in fresh];validate(fresh,rr);return time.monotonic()-start

def pilot():
 assert json.loads((D/'INSTRUMENT_CONTROLS.json').read_text())['status']=='PASS';ts=ids(639000000,8);q,r,t=cohort('pilot',ts)
 M.clock('pilot_validation_before');start=time.monotonic();validate(q,r);t['physical_and_recount']=time.monotonic()-start
 selected=[t for lang in ('en','fi') for t in ts if (t%9<3)==(lang=='en')][:2]
 t['regeneration_two_blocks']=regeneration(selected,q,'pilot');M.clock('pilot_validation_checkpoint')
 total=t['generation']+t['count']+t['report']+t['physical_and_recount'];forecast=2*total*8+4*t['regeneration_two_blocks']+1200;elapsed=M.clock('pilot_budget')
 status='PASS' if forecast<=5400 and forecast<=7200-elapsed else 'BUDGET_STOP';save('PILOT_GATE.json',dict(status=status,blocks=16,timings_seconds=t,forecast_seconds=forecast,remaining_seconds=7200-elapsed,formula='2 * 8 * (pilot generation + count + report + physical/recount) + 4 * two-block regeneration + 1200'))
 print(status,forecast,flush=True)
def main():
 assert json.loads((D/'PILOT_GATE.json').read_text())['status']=='PASS';q,r,t=cohort('main',ids(639100000,64));save('MAIN_TIMING.json',t)
 M.clock('main_validation_before');start=time.monotonic();validate(q,r);alltime=time.monotonic()-start
 ts=ids(639100000,64);selected=[x for lang in ('en','fi') for x in [i for i in ts if (i%9<3)==(lang=='en')][:4]];regen=regeneration(selected,q,'main')
 rebuild=G/'rebuild';write_report(rows(G/'main/rows.jsonl'),rebuild)
 for fn in ('tables.json','tables.md','bootstrap.json'):assert (rebuild/fn).read_bytes()==(G/'main/tables'/fn).read_bytes()
 save('VALIDATION.json',dict(status='PASS',physical_originals=len(q),characters=sum(sum(map(len,x['S'])) for x in q),independent_lag_arrays=len(q),independently_reduced_regenerated_carriers=16,regenerated_trials=selected,regeneration_seconds=regen,all_physical_recount_seconds=alltime,canonical_table_rebuild=True,shared_discovery_and_source=True));M.clock('main_validation_checkpoint')
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='fixtures':fixtures()
 elif mode=='pilot':pilot()
 elif mode=='main':main()
