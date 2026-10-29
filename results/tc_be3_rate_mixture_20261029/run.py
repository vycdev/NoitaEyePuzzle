import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import sys,json,hashlib,datetime,time,random,statistics,math,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
O=Path(__file__).resolve().parent; G=O/'generated'; L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2'); L1=Path('/Users/vycdev/code/NoitaEyePuzzle');sys.path.insert(0,str(L/'scripts'))
import shape,onset,independent as I,marathon8b_card_20261029 as C
START=datetime.datetime.fromisoformat('2026-10-29T14:52:14+00:00'); CAP=10800

def now():return datetime.datetime.now(datetime.timezone.utc)
def clock(stage):
 elapsed=(now()-START).total_seconds(); z={'stage':stage,'utc':now().isoformat(),'elapsed_awake_seconds':elapsed,'remaining':CAP-elapsed}; print(json.dumps(z),flush=True)
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 assert elapsed<CAP-1200,'delivery reserve'
def pin(p):
 p=Path(p);b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(n,x):(O/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def rows(p):return [json.loads(x) for x in Path(p).read_text().splitlines()]
def checkpins():
 for p in read(O/'PROTOCOL.json')['pins']:
  assert pin(p['path'])==p,p['path']
def node(script,args,out,seconds=1200):
 e=os.environ.copy();e.update(NOITA_DATA_ROOT=str(L1),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 with (G/(out+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/script),*map(str,args)],stdout=f,stderr=f,env=e,check=True,timeout=seconds)
def independent_lags(S):
 c=[0]*64;n=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j];d=I.lcp(a,b)
   if not 0<d<min(len(a),len(b)):continue
   for k in range(1,65):
    if d+k<min(len(a),len(b)):n[k-1]+=1;c[k-1]+=a[d+k]==b[d+k]
 return c,n
def ishape(c,n):
 total=sum(c[:4]);
 if not total:return 1000000.
 x=[66*v/total for v in c[:4]];w=[n[0]*14/31,*n[1:4]];mu=[66*v/sum(w) for v in w]
 return 2*math.fsum(a*math.log(a/b)-a+b if a else b for a,b in zip(x,mu))
def slope(c,n):
 x=list(range(5,33)); y=[c[k-1]/n[k-1] for k in x];xm=statistics.mean(x);ym=statistics.mean(y);return sum((a-xm)*(b-ym) for a,b in zip(x,y))/sum((a-xm)**2 for a in x)
def score(q):
 z=C.score(q)[0]; a=onset.recount(q['S']);sh=shape.from_lags(a['lag_counts'],a['opportunities']);z.update({k:q[k] for k in ['id','trial','language','book']});z.update({k:a[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']});z.update({k:sh[k] for k in ['shape','inside','R_early','R_flat']});z.update(C6=q['values']['C6'],slope=slope(a['lag_counts'],a['opportunities']),attempts=q['structural_attempts'],rejections=q['rejections'],guards=sum(x['guards'] for x in q['trace']),rate=q.get('rate',12));return z
def audit(q,s):
 assert I.decode(q)==q['pt']; v=I.measure(q,[24,24,24,5,9,5,20,20,20]);
 for k,x in v.items():assert (x is None and s[k] is None) or abs(x-s[k])<1e-9,(k,x,s[k])
 c,n=independent_lags(q['S']); assert c==s['lag_counts'] and n==s['opportunities']; bins=[sum(c[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32)]];opp=[sum(n[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32)]];assert abs(ishape(bins,opp)-s['shape'])<1e-9;assert abs(slope(c,n)-s['slope'])<1e-12

def precheck():
 clock('before precheck');checkpins(); old=L/'results/tc_late_onset_20261029'; manifest=read(old/'GENERATED_MANIFEST.json')['files']
 for name in ['pilot_packets.jsonl','pilot_scores.jsonl','confirm_packets.jsonl','confirm_scores.jsonl']:
  p=old/'generated'/name; assert pin(p)==next(x for x in manifest if x['path']==str(p))
 node('source_check.cjs',[],'source_check');source=read(G/'source_check.log');assert len(source)==64
 saved=[q for q in rows(old/'generated/confirm_packets.jsonl') if q['id']=='TB3'][:8];jobs=[{k:q[k] for k in ['id','trial','m','level','c','stage']} for q in saved];(G/'precheck_jobs.json').write_text(json.dumps(jobs));node('worker.cjs',['normal',G/'precheck_jobs.json',G/'precheck_packets.jsonl',time.time()+600],'precheck');regen=rows(G/'precheck_packets.jsonl');assert saved==regen,'full packet discrepancy'
 refs={(s['id'],s['trial']):s for s in rows(old/'generated/confirm_scores.jsonl')};oldshape={(s['id'],s['trial']):s for s in rows(L/'results/tc_lag_profile_20261029/generated/saved_shape_scores.jsonl')}; errs=[]
 for q in saved:
  s=score(q);ref=refs[q['id'],q['trial']];sh=oldshape[q['id'],q['trial']];
  for k,v in ref.items():
   if k in s:
    if isinstance(v,float):assert abs(v-s[k])<1e-9,(k,v,s[k]);errs.append(abs(v-s[k]))
    else:assert v==s[k],k
  assert abs(s['shape']-sh['shape'])<1e-9;audit(q,s)
  assert all(e['at']==e['fork']+1 and e['L']==3 for e in q['edits'])
 shape.fixtures(); f=read(L/'results/tc_lag_profile_20261029/HAND_FIXTURE.json'); assert f==shape.fixtures()
 save('PRECHECK.json',{'status':'PASS','utc':now().isoformat(),'saved_complete_packets':8,'source_equivalence_trials':16,'rate_checks':source,'independent_decode_rescore':8,'saved_D66':8,'max_scalar_error':max(errs,default=0),'hand_fixture':True});clock('PRECHECK_PASS')

def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for p in zip(*a) for x in p]
def draws(t):return random.Random(int.from_bytes(hashlib.sha256(json.dumps([146000000,'rate',t],separators=(',',':')).encode()).digest(),'big')).choice([0,3,30])
def gen(stage,base,n):
 clock(stage+' generation');checkpins();jobs=[dict(id=a,trial=t,m=16,level=3,c=.015673386,stage=stage,rate=12 if a=='BASE' else draws(t)) for t in balanced(base,n) for a in ['BASE','MIX']];(G/(stage+'_jobs.json')).write_text(json.dumps(jobs));node('worker.cjs',['normal',G/(stage+'_jobs.json'),G/(stage+'_packets.jsonl'),time.time()+7200],stage,7200);qs=rows(G/(stage+'_packets.jsonl'));assert len(qs)==2*n
 ss=[]
 for q in qs:
  assert q['roundtrip_characters']==1027 and q['doubles']==0 and all(x['guards']==0 for x in q['trace']); assert all(e['at']==e['fork']+1 and e['L']==3 for e in q['edits']);ss.append(score(q))
 (G/(stage+'_scores.jsonl')).write_text(''.join(json.dumps(s,allow_nan=False)+'\n' for s in ss));save(stage.upper()+'_SEAL.json',{'utc':now().isoformat(),'files':[pin(G/(stage+'_jobs.json')),pin(G/(stage+'_packets.jsonl')),pin(G/(stage+'_scores.jsonl'))]});clock(stage+' sealed');return qs,ss
def cell(ss):
 ca=C.summarize(ss);oc=lambda s:s['b']>=110.904 and s['C6']>=32.5091324 and s['S2']<=66 and s['E8'] is not None and s['E8']<=.227
 bins=[sum(s['bins'][i] for s in ss) for i in range(5)];opps=[sum(sum(s['opportunities'][a:b]) for s in ss) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 return {'n':len(ss),'card':ca,'D66_median':statistics.median(s['shape'] for s in ss),'slope_median':statistics.median(s['slope'] for s in ss),'onset_corner':sum(map(oc,ss)),'onset_shape':sum(oc(s) and s['inside'] for s in ss),'bins':bins,'opportunities':opps,'undefined_E8':sum(s['E8'] is None for s in ss),'attempts':sum(s['attempts'] for s in ss),'opening_rejections':sum(s['rejections']['opening_tree'] for s in ss),'guards':sum(s['guards'] for s in ss)}
def pilot():
 qs,ss=gen('pilot',146020000,32);a=[s for s in ss if s['id']=='BASE'];b=[s for s in ss if s['id']=='MIX'];diff=[y['shape']-x['shape'] for x,y in zip(a,b)];obs=sum(diff);rng=random.Random(146029999);p=(1+sum(sum(d*(1 if rng.getrandbits(1) else -1) for d in diff)<=obs for _ in range(9999)))/10000;ca=cell(a);cb=cell(b);ok=p<.01 and all(x['hits'][0]>=4 for x in cb['card']['structure'].values()) and not cb['undefined_E8'];save('PILOT.json',{'utc':now().isoformat(),'BASE':ca,'MIX':cb,'paired_mean_D66_difference':statistics.mean(diff),'paired_permutation_p':p,'permutations':9999,'pass':ok,'reading':'ADVANCE' if ok else 'PILOT STOP/TOO WEAK'});clock('pilot aggregate checkpoint');return ok
if __name__=='__main__':globals()[sys.argv[1]]()
