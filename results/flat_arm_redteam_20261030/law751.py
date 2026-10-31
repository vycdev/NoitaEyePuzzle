from audit751 import *
import subprocess,copy
FREQ=json.loads((ROOT/'results/sticky_class_dose_20261030/FREQUENCIES.json').read_text())
law=C.CDLL(str(G/'law751.dylib'));law.prediction751.argtypes=[I,I,C.POINTER(C.c_double),C.c_int,C.c_int,C.POINTER(C.c_double)];law.iid751.argtypes=[I,I,C.POINTER(C.c_double),C.c_int,C.c_int,C.c_uint64,C.POINTER(C.c_int64)]
def predict(k,lang,maximum=64):
 U=ints(sum(k['actions'],[]));read=ints(k['read']);pi=(C.c_double*len(k['read']))(*FREQ[lang]['pi']);v=(C.c_double*maximum)();law.prediction751(U,read,pi,len(k['read']),maximum,v);probs=list(v)
 return dict(probs=probs,total=sum(probs[g-1]*sum(n-g for n in L) for g in range(2,13)))
def legal(k):
 A=len(k['read']);assert len(set(k['read']))==A
 if k.get('kind')=='RAIL':
  assert all(U[p]%2==1 for U in k['actions'] for p in range(0,81,2))
 assert sorted(k['deck'])==list(range(83)) and sorted(k['S'])==list(range(83))
 for a,U in enumerate(k['actions']):
  assert sorted(U)==list(range(83))
  if k.get('kind')!='RAIL':assert k['read'][a] not in [U[p] for p in k['read']]
 return True

def run_node(mode,jobs,dest,timeout_seconds=None):
 j=G/(dest+'.jobs.json');j.write_text(canon(jobs));out=G/(dest+'.jsonl');env=os.environ.copy();env.update(TMPDIR=str(G/'tmp'),UV_THREADPOOL_SIZE='1',EDIT_NAMESPACE='751000000',NOITA_DATA_ROOT=str(ROOT/'results/sticky_class_dose_20261030/generated/public'),PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(G/'cache'))
 t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'factory751.cjs'),mode,str(j),str(out)],env=env,check=True,timeout=timeout_seconds or max(1,12900-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()));return out,time.monotonic()-t

def stage1():
 from scipy.stats import fisher_exact
 clock('stage1_start');saved=ROOT/'results/sticky_class_dose_20261030/generated/main/packets.jsonl';counts=collections.Counter();keys=[];replay=0;char=0
 for q in map(json.loads,open(saved)):
  if q['control']:continue
  if counts[q['id'],q['language']]<32:
   k=q['key'];legal(k);assert [codec(k,s) for s in q['pt']]==q['S'];assert [codec(k,s,True) for s in q['S']]==q['pt'];assert [codec(k,s,physical=True) for s in q['S']]==q['pt'];counts[q['id'],q['language']]+=1;replay+=1;char+=1027;keys.append((k,q['language']))
  if replay==192:break
 # Real illegal keys: duplicate readers and a permutation with emitted site in next bank.
 k=copy.deepcopy(keys[0][0]);k['read'][1]=k['read'][0]
 try:legal(k);raise RuntimeError('duplicate-reader consumer escaped')
 except AssertionError:pass
 k=copy.deepcopy(keys[0][0]);a=0;dest=k['read'][0];U=k['actions'][0];p=U.index(dest);q=k['read'][0];U[p],U[q]=U[q],U[p]
 try:legal(k);raise RuntimeError('illegal bank escaped')
 except AssertionError:pass
 save('SAVED_PHYSICAL_LEGALITY.json',dict(blocks=replay,characters=char,balanced=dict((str(k),v) for k,v in counts.items()),legal_keys=len(keys),illegal_rejected=['repeated readers','r_a in U_a(R)']))
 # Fixed saved key-law means, computed with our formula on every saved original.
 savedmeans=collections.defaultdict(list);savedreject=collections.defaultdict(lambda:[0,0]);saveddose=collections.defaultdict(list)
 for q in map(json.loads,open(saved)):
  if q['control']:continue
  k=q['key'];arm=q['id'];pr=predict(k,q['language']);savedmeans[arm].append(pr['total']);saveddose[arm].append(q['dose']['realized'])
  if arm!='K0':savedreject[arm][0]+=sum(k['core_attempts'])-len(k['read']);savedreject[arm][1]+=sum(k['core_attempts'])
 expected={a:{'predicted_mean':statistics.mean(v),'dose_mean':statistics.mean(saveddose[a]),'dose_median':statistics.median(saveddose[a]),'rejection':savedreject[a][0]/savedreject[a][1] if savedreject[a][1] else None} for a,v in savedmeans.items()};save('LAW_EXPECTED_BEFORE_DRAWS.json',{'saved_key_values':expected,'tolerances':json.loads((D/'PROTOCOL.json').read_text())['law_expected']})
 # Exactly4096 unconditioned K0 keys per language;1024 fresh flat/R63 accepted keys each.
 jobs=[]
 for lang,A in [('en',27),('fi',30)]:
  for i in range(4096):jobs.append(dict(arm='K0',A=A,language=lang,trial=751010000+(0 if lang=='en' else 10000)+i))
 for a,arm in enumerate(['SWAP_CROSS_025','SHUFFLE_LEAK_020','R_6_3']):
  for i in range(1024):jobs.append(dict(arm=arm,A=27 if i%2==0 else 30,language='en' if i%2==0 else 'fi',trial=751040000+a*2000+i))
 path,seconds=run_node('keys',jobs,'law_keys');fresh=collections.defaultdict(list);doses=collections.defaultdict(list);reject=collections.defaultdict(lambda:[0,0]);low=collections.defaultdict(list);controls=[];jsdiff=0
 for row in map(json.loads,open(path)):
  k=row['key'];legal(k);arm=row['arm'];lang=row['language']
  if arm=='R_6_3':continue
  p=predict(k,lang);fresh[arm].append(p['total']);doses[arm].append(k.get('dose',{}).get('realized',0))
  if row['prediction']:assert max(abs(x-y) for x,y in zip(p['probs'],row['prediction']['probs']))<1e-12
  if arm=='K0':low[lang].append(p['total']<150)
  else:reject[arm][0]+=sum(k['tape_attempts'])-len(k['read']);reject[arm][1]+=sum(k['tape_attempts'])
  if len(controls)<64 and arm=='K0' and (len(controls)<32 if lang=='en' else True):controls.append((k,lang,p))
 out={}
 for arm in ['SWAP_CROSS_025','SHUFFLE_LEAK_020']:
  rr=reject[arm][0]/reject[arm][1];dr=statistics.mean(doses[arm]);pm=statistics.mean(fresh[arm]);expect=.88469 if arm=='SWAP_CROSS_025' else .90454
  # Shuffle realized dose is a key distribution: requested .19512 is its saved median.
  dosepass=abs(dr-.27315)<=.005 if arm=='SWAP_CROSS_025' else statistics.median(doses[arm])==8/41
  out[arm]=dict(n=len(fresh[arm]),rejection=rr,rejection_pass=abs(rr-expect)<=.015,dose_mean=dr,dose_median=statistics.median(doses[arm]),dose_pass=dosepass,predicted_mean=pm,saved_predicted_mean=expected[arm]['predicted_mean'],predicted_pass=abs(pm-expected[arm]['predicted_mean'])<=4)
 lo={}
 for lang,target in [('en',78),('fi',94)]:
  n=len(low[lang]);k=sum(low[lang]);p=float(fisher_exact([[k,n-k],[target,4096-target]]).pvalue);lo[lang]=dict(n=n,accepted=k,rate=k/n,exact95=__import__('audit751').interval(k,n),draws_per_accepted=n/k,p_vs_saved=p,pass_=p>.01)
 save('KEY_FACTORY_LAW.json',dict(seconds=seconds,factories=out,low_unconditioned=lo,legal_fresh_keys=len(jobs),K0_predicted_mean=statistics.mean(fresh['K0'])))
 # 64 exact expected tables sealed before independent physical-card iid simulation.
 save('IID_EXPECTED.json',[{'key_hash':digest(k),'language':lang,'prediction':p} for k,lang,p in controls]);N=16384;alpha=.01;m=64*64;bound=math.sqrt(math.log(2*m/alpha)/(2*N));worst=0;fails=[]
 for idx,(k,lang,p) in enumerate(controls):
  U=ints(sum(k['actions'],[]));read=ints(k['read']);pi=(C.c_double*len(k['read']))(*FREQ[lang]['pi']);outc=(C.c_int64*64)();law.iid751(U,read,pi,len(k['read']),N,751070000+idx,outc)
  for g,(obs,prob) in enumerate(zip(outc,p['probs'])):
   err=abs(obs/N-prob);worst=max(worst,err)
   if err>bound:fails.append([idx,g+1,obs,prob])
 save('IID_CHECK.json',dict(keys=len(controls),streams_per_key=N,gaps=64,simultaneous_Hoeffding_alpha=alpha,bound=bound,worst_error=worst,failures=fails))
 assert not fails and all(all(v[x] for x in ['rejection_pass','dose_pass','predicted_pass']) for v in out.values()) and all(v['pass_'] for v in lo.values())
 clock('stage1_law_complete');print(canon({'law':out,'low':lo,'seconds':seconds}),flush=True)
if __name__=='__main__':stage1()
