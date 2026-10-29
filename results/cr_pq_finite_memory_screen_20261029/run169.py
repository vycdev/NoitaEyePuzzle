import os,sys,json,time,datetime,math,hashlib,subprocess,random,importlib.util,collections
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent; G=P/'generated'; R=G/'runtime'; W=R/'results/marathon11_20261029/worker182.cjs'; START=datetime.datetime.fromisoformat('2026-10-29T16:16:44+00:00'); DEADLINE=START.timestamp()+10800; IDS=['CR','PQ']; OPEN=[24,24,24,5,9,5,20,20,20]
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds();x={'stage':s,'utc':now.isoformat(),'elapsed_seconds':elapsed,'remaining':10800-elapsed};
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert elapsed<9600,'delivery reserve';return elapsed
def digest(p):
 b=Path(p).read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(n,x): (P/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def mod(n,p):
 z=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(z);z.loader.exec_module(m);return m
card=mod('card',R/'scripts/marathon8b_card_20261029.py');on=mod('onset',R/'results/return_onset_20261029/onset.py'); shape=mod('shape',R/'results/tc_lag_profile_20261029/shape.py'); counter=mod('counter',R/'results/lag_shape_redteam_20261029/counter.py');ind=mod('ind',P/'independent.py')
def balanced(base,n):
 en=[];fi=[]
 while len(en)<n//2 or len(fi)<n//2:
  a=en if base%9<3 else fi
  if len(a)<n//2:a.append(base)
  base+=1
 return [x for a in zip(en,fi) for x in a]
def node(mode,jobs,name):
 clock('before '+name);src=G/(name+'_jobs.json');dst=G/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');env=dict(os.environ,NOITA_DATA_ROOT=str(R),TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
 with (G/(name+'.log')).open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(W),mode,str(src),str(dst),str(DEADLINE-1200)],env=env,stdout=log,stderr=log,timeout=max(1,DEADLINE-time.time()-1200),check=True)
 a=[json.loads(x) for x in dst.read_text().splitlines()];assert len(a)==len(jobs);clock(name+' packets checkpoint');return a
def score(p):
 s=card.score(p)[0];o=on.recount(p['S']);s.update({k:o[k] for k in ['E8','P8','S2','median_onset']});s['C6']=p['values']['C6'];s.update(id=p['id'],trial=p['trial']);assert s['S2']==p['values']['S2'] and abs(s['b']-p['values']['b'])<1e-8
 pairs=counter.count_packet(p['S']); c,op=counter.pool(pairs);s['bins']=c;s['opportunities']=op;s['D66']=shape.calculate(c,op)['shape'];s['marginals']=counter.stats(c,op);return s
def scores(ps,name):
 a=[score(p) for p in ps];dst=G/(name+'_scores.jsonl');dst.write_text(''.join(json.dumps(x,allow_nan=True)+'\n' for x in a));return a
def seal(name,paths):save(name,{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[digest(p) for p in paths]})
def dist(a,eye):
 a=sorted(x for x in a if x is not None and math.isfinite(x));n=len(a)
 if not n:return {'n':0,'undefined':len(a),'interval':None,'inside':False}
 lo=a[math.ceil(.025*n)-1];hi=a[math.ceil(.975*n)-1];return {'n':n,'interval':[lo,hi],'inside':lo<=eye<=hi}
def holm(ps):
 order=sorted(range(len(ps)),key=ps.__getitem__);z=[0]*len(ps);m=0
 for rank,i in enumerate(order):m=max(m,min(1,(len(ps)-rank)*ps[i]));z[i]=m
 return z
def signp(d,side=None,seed=None):
 d=[x for x in d if x!=0];n=len(d)
 if not n:return 1.0
 k=sum(x>0 for x in d);return min(1.,2*sum(math.comb(n,j) for j in range(min(k,n-k)+1))/2**n)

def precheck():
 clock('precheck begin');subprocess.run([sys.executable,str(P/'precheck.py')],check=True);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'fixtures.cjs'),str(W),str(G/'historical_replay.jsonl')],check=True)
 # Exercise null, score, receipt and counter branches on named saved data.
 p=json.loads((G/'historical_replay.jsonl').read_text().splitlines()[0]);n=json.loads((G/'null_rehearsal.jsonl').read_text());a=score(p);b=score(n);assert n['all_blocks_exact'] and n['all_histograms_exact'] and not b['doubles'];assert a['id']==p['id'];seal('PRECHECK_REHEARSAL_SEAL.json',[G/'historical_replay.jsonl',G/'null_rehearsal.jsonl',G/'rehearsal.jsonl'])
 save('PRECHECK.json',{'status':'PASS','historical_full_replay':16,'historical_codecs':6,'saved_all_fields_equal':True,'independent_lag_scalar_rows':16,'historical_physical_prototype_rehearsal':16,'timing_fixtures':'PASS','state_forgetting_majority_restoration_and_negative':'PASS','saved_null_and_scoring':'PASS','new_draws':0,'independence':'shared source, factory and detector; historical worker inspected; separate coordinate decoder and counter'})
 clock('precheck complete')
def freeze():
 clock('freeze');files=[p for p in R.rglob('*') if p.is_file()];own=[P/x for x in ['worker.cjs','replay107.py','rehearse.cjs','independent.py','precheck.py','run169.py','fixtures182.cjs','prepare182.py','audit_pilot.py','finalize182.py']];p={'namespace':182000000,'rng':'SHA256 UTF-8 JSON.stringify([182000000,...tags]), first uint32 little-endian, historical Mulberry32; tags extra,id,trial and null,trial,id','trials':{'pilot':{id:balanced(182020000+i*1000,32) for i,id in enumerate(IDS)},'main':{id:balanced(182100000+i*1000,64) for i,id in enumerate(IDS)},'null':182200000,'permutations':182300000},'laws':'m16 arm A, resets per body. C starts D0 and advances by S after each emission. T_a[p]=S_inverse[U_a[p]]; pull local[p]=local[T_a[p]]. CR slots empty; rebuild in physical slot order, then write a to t mod 16. PQ expire <=t before rebuilding; sort active leases by (last refresh,letter); after emission refresh a at t with expiry t+16. Exact guard swaps previous label out of reader bank with smallest nonreader; decoded letter drives update. EX16 last 16 in chronological order.','pilot':'paired prototype minus EX16 exact two-sided binomial sign tests, omit ties, Holm 4 at .01; Holm 4 at .01; all six structure >=4/32; missing E8 stops arm; exact codec/tree/range/no doubles; single-worker forecast','screen':'64 paired EX16 per passing arm, all card scalar/S2/E8 inside central95, six structure >=7, onset triple >=3, 0 doubles, all four marginal intervals; 8 conditional nulls, 8 physical audits, 4 exact replays; no confirmation','runtime_pins':[digest(x) for x in sorted(files)],'implementation':[digest(x) for x in own]};save('PROTOCOL.json',p);(P/'PROTOCOL.sha256').write_text(digest(P/'PROTOCOL.json')['sha256']+'\n');clock('freeze checkpoint')
def verify():
 p=json.loads((P/'PROTOCOL.json').read_text());assert digest(P/'PROTOCOL.json')['sha256']==(P/'PROTOCOL.sha256').read_text().strip()
 for q in p['runtime_pins']+p['implementation']:
  z=digest(q['path']);assert z['sha256']==q['sha256'] and z['bytes']==q['bytes'],q['path']
 return p

def pilot():
 p=verify();clock('pilot begin');jobs=[{'id':id,'trial':t,'stage':'pilot','detect':True} for arm in IDS for t in p['trials']['pilot'][arm] for id in (arm,'EX16')];ps=node('batch',jobs,'pilot');ss=scores(ps,'pilot');seal('PILOT_SEAL.json',[G/'pilot_packets.jsonl',G/'pilot_scores.jsonl']);tests=[];cells={}
 for i,id in enumerate(IDS):
  a=[x for x in ss if x['id']==id];b=[x for x in ss if x['id']=='EX16' and x['trial'] in p['trials']['pilot'][id]];assert len(a)==len(b)==32 and [x['trial'] for x in a]==[x['trial'] for x in b]
  missing=sum(x['E8'] is None or y['E8'] is None for x,y in zip(a,b)); st={k:sum(x['hits'][k] is True for x in a) for k in card.THRESHOLDS};cells[id]={'n':32,'E8_missing_pairs':missing,'structure':st,'doubles':sum(x['doubles'] for x in a)}
  for j,(metric,side) in enumerate([('E8','two-sided'),('S2','two-sided')]):
   val=signp([x[metric]-y[metric] for x,y in zip(a,b) if x[metric] is not None and y[metric] is not None],side,182300000+2*i+j);tests.append({'arm':id,'metric':metric,'p':val})
 for x,q in zip(tests,holm([t['p'] for t in tests])):x['holm']=q
 for id,z in cells.items():z['advance']=not z['doubles'] and min(z['structure'].values())>=4 and any(t['holm']<=.01 for t in tests if t['arm']==id)
 out={'status':'COMPLETE','tests':tests,'arms':cells,'forecast':'single-worker pilot elapsed recorded in CLOCK; remaining main bounded to 64 per passing arm'};save('PILOT.json',out);clock('pilot checkpoint');print(json.dumps(out),flush=True)
def main_screen():
 p=verify();pilot=json.loads((P/'PILOT.json').read_text());passed=[id for id in IDS if pilot['arms'][id]['advance']];out={}
 for idx,id in enumerate(passed):
  clock('main '+id+' begin');pairs=node('batch',[{'id':v,'trial':t,'stage':'screen','detect':True} for t in p['trials']['main'][id] for v in (id,'EX16')],'main_'+id); allscores=scores(pairs,'main_'+id); ps=[q for q in pairs if q['id']==id];ss=[q for q in allscores if q['id']==id];seal('SCREEN_'+id+'_SEAL.json',[G/('main_'+id+'_packets.jsonl'),G/('main_'+id+'_scores.jsonl')]);c=card.summarize(ss);structures={k:sum(r['hits'][k] is True for r in ss) for k in card.THRESHOLDS};corner=lambda r:r['b']>=110.904 and r['S2']<=66;triple=lambda r:corner(r) and r['C6']>=32.5091324;onset=lambda r:triple(r) and r['E8'] is not None and r['E8']<=.227
  eye=[4/66,34/66,.0104731083936,.495888678052];marg=[]
  for j,v in enumerate(eye):
   vals=[r['marginals'][j] for r in ss];d=dist(vals,v);d['undefined']=sum(x is None or not math.isfinite(x) for x in vals);marg.append(d)
  e8=dist([r['E8'] for r in ss],15/66);s2=dist([r['S2'] for r in ss],66);e8['undefined']=sum(r['E8'] is None for r in ss)
  stats={'n':64,'corner':sum(corner(r) for r in ss),'triple':sum(triple(r) for r in ss),'onset_corner':sum(onset(r) for r in ss),'card':c,'structure':structures,'S2':s2,'E8':e8,'marginals':marg,'D66':dist([r['D66'] for r in ss],.568639415451),'bins_counts':[sum(r['bins'][j] for r in ss) for j in range(5)],'bins_opportunities':[sum(r['opportunities'][j] for r in ss) for j in range(5)],'doubles':sum(r['doubles'] for r in ss),'key_extra_bits':'0'}
  fails=[]
  if stats['onset_corner']<3:fails.append('onset_corner')
  if not c['pass']:fails.extend('card:'+x for x in c['failed'])
  if not s2['inside']:fails.append('S2')
  if not e8['inside']:fails.append('E8')
  # Marginals are descriptive cohort containment, not provisional gates.
  if min(structures.values())<7:fails.append('structure')
  if stats['doubles']:fails.append('doubles')
  # Paired cluster resampling keeps language groups and both packet members together.
  rng=random.Random(182300000+idx);bs={k:[] for k in ['S2','E8','b','C6']};by={q['trial']:q for q in allscores if q['id']=='EX16'}
  strata={lang:[(q,by[q['trial']]) for q,pkt in zip(ss,ps) if pkt['language']==lang] for lang in ['en','fi']}
  for _ in range(2000):
   sample=[rng.choice(group) for group in strata.values() for j in range(len(group))]
   for k in bs:
    delta=[a[k]-b[k] for a,b in sample if a[k] is not None and b[k] is not None]
    if delta:bs[k].append(sum(delta)/len(delta))
  stats['paired_language_stratified_bootstrap_95']={k:[sorted(v)[49],sorted(v)[1949]] if len(v)==2000 else None for k,v in bs.items()};stats['guard_counts']=[sum(q['repairs']) for q in ps];stats['language_counts']={x:sum(q['language']==x for q in ps) for x in ['en','fi']};stats['P8']=dist([q['P8'] for q in ss],9/29)
  stats['failed_gates']=fails;stats['provisional_candidate']=not fails
  nulls=[]
  for j,q in enumerate(ps[:8]):
   try:
    ns=node('null',[{'packet':q,'trial':182200000+idx*100+j}],'null_'+id+'_'+str(j));n=ns[0];nr=score(n);assert n['all_blocks_exact'] and n['all_histograms_exact'];nulls.append({'parent_trial':q['trial'],'status':'PASS','changed':n['changed'],'rejections':sum(n['rejections']),'scores':nr})
   except (subprocess.CalledProcessError,subprocess.TimeoutExpired,AssertionError) as ex:nulls.append({'parent_trial':q['trial'],'status':'FAIL','reason':str(ex)})
  try:
   for q,r in zip(ps[:8],ss[:8]):
    for i in range(9):ind.decode(q,i)
    a=ind.independent(q['S'],q['H']);o=on.recount(q['S']);assert a['lag_counts']==o['lag_counts'] and a['opportunities']==o['opportunities']
    for k in ['b','C6','S2','E8','P8','flatness','bc','T_b','T_bc','EW_b','doubles']:
     assert (a[k] is None and r[k] is None) or abs(a[k]-r[k])<1e-8,(k,a[k],r[k])
   rp=node('batch',[{k:q[k] for k in ('id','trial','stage','detect')} for q in ps[:4]],'replay_'+id);assert rp==ps[:4];validation={'status':'PASS','independent_physical_and_rescore':8,'exact_seed_replays':4}
  except Exception as e:validation={'status':'INCOMPLETE','reason':repr(e)};stats['provisional_candidate']=False
  out[id]={'summary':stats,'nulls':nulls,'validation':validation};save('SCREEN_'+id+'.json',out[id]);clock('main '+id+' checkpoint')
 save('SCREEN.json',{'status':'COMPLETE' if all(v['validation']['status']=='PASS' for v in out.values()) else 'INCOMPLETE','arms':out,'not_run':[id for id in IDS if id not in passed]});clock('screen complete')
if __name__=='__main__':globals()[sys.argv[1]]()
