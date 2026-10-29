import os,sys,json,time,hashlib,subprocess,statistics,math,datetime
from pathlib import Path
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[x]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
P=Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
from codec220 import run,returns
from inference220 import test,outcome
import validation220 as V

def clock(stage):
 utc=datetime.datetime.now(datetime.timezone.utc); elapsed=max((utc-datetime.datetime.fromisoformat('2026-10-29T17:38:09+00:00')).total_seconds(),time.monotonic()-971256.83095025)
 x={'stage':stage,'utc':utc.isoformat(),'seconds':elapsed}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 if elapsed>=10800:raise RuntimeError('awake cap')
 print(json.dumps(x),flush=True);return elapsed

def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def records(p):
 with p.open() as f:
  for line in f:yield json.loads(line)
def check(q):
 k=q['key'];z=dict(k,U=k['actions']); h=q['h']; total=0
 assert sorted(k['deck'])==list(range(83)) and len(set(k['read']))==len(k['read'])
 assert all(sorted(a)==list(range(83)) for a in k['actions']+k['fast'])
 for pt,ct,tr in zip(q['pt'],q['S'],q['trace']):
  encoded,g=run(pt,z,h);assert encoded==ct and g==tr['guards']
  dec,g2=V.physical(k,ct,h,True);assert dec==pt and g==g2
  assert all(a!=b for a,b in zip(ct,ct[1:]));total+=len(ct)
 assert total==1027

def js(script,inp,out):
 if out.exists():raise RuntimeError('output exists')
 subprocess.run(['node',str(P/script),str(inp),str(out)],check=True,env=os.environ.copy())

def produce(trials,name):
 tmp=G/(name+'_trials.json'); save(tmp,trials); raw=G/(name+'_source.jsonl'); js('factory220.cjs',tmp,raw)
 output=G/(name+'_ciphertexts.jsonl')
 with output.open('x') as f:
  for s in records(raw):
   for h in (2,4):
    for control in (False,True):
     key=s['shuffled'] if control else s['key'];k=dict(key,U=key['actions']);ct=[];trace=[]
     for msg in s['pt']:
      a,g=run(msg,k,h);ct.append(a);trace.append({'guards':g})
     q={'id':'TS4','stage':'fresh220','trial':s['trial'],'h':h,'control':control,'pt':s['pt'],'S':ct,'key':key,'trace':trace,'book':s['book'],'language':s['language'],'edits':s['edits'],'structural_attempts':s['attempts'],'key_attempts':s['key_attempts'],'rejections':{'opening_tree':s['attempts']-1,'doubles':0}}
     check(q);f.write(json.dumps(q,separators=(',',':'))+'\n')
 return output

def score(q):
 sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts')
 import marathon8b_card_20261029 as C
 sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane13/results/ts_frame_capability_valid_screen_20261029')
 import counter155
 x=C.score(q)[0]; direct=V.scalar(q);
 for k,v in direct.items(): assert abs(v-(q['values']['C6'] if k=='C6' else x[k]))<1e-8,(q['trial'],q['h'],k,v,x.get(k))
 counts,opp=V.profile(q['S']); assert counts[:32]==returns(q['S']) and sum(counts[:32])==q['values']['S2']
 bins=[sum(counts[a:b]) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))];o=[sum(opp[a:b]) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))]
 x.update({'trial':q['trial'],'h':q['h'],'control':q['control'],'language':q['language'],'book':q['book'],'S2':sum(counts[:32]),'E8':sum(counts[:8])/sum(counts[:32]) if sum(counts[:32]) else None,'C6':q['values']['C6'],'guards':sum(z['guards'] for z in q['trace']),'lag_counts':counts,'opportunities':opp,'bins':bins,'marginals155':counter155.stats(bins,o),'attempts':q['structural_attempts']})
 for k,v in x.items():
  if isinstance(v,float) and not math.isfinite(v):x[k]=str(v)
 x['marginals155']=[str(v) if isinstance(v,float) and not math.isfinite(v) else v for v in x['marginals155']]
 return x

def analyze():
 clock('analysis start'); files=[G/'first4_ciphertexts.jsonl',G/'remaining28_ciphertexts.jsonl']; combined=G/'sealed_ciphertexts.jsonl'
 with combined.open('x') as out:
  for p in files:out.write(p.read_text())
 seal={'packets':128,'sha256':digest(combined),'bytes':combined.stat().st_size,'sealed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};save(P/'CIPHERTEXT_SEAL.json',seal)
 detected=G/'detected.jsonl';js('detect220.cjs',combined,detected)
 rows=[];valid=[]
 for q in records(detected):
  check(q); row=score(q); n=V.windows(q);valid.append(n);rows.append(row)
 assert len(rows)==128
 save(G/'rows.json',rows); idx={(x['trial'],x['h'],x['control']):x for x in rows}; trials=json.loads((P/'PROTOCOL.json').read_text())['trials'];d=[idx[t,2,False]['S2']-idx[t,4,False]['S2'] for t in trials]
 t=test(d); a,b=V.subset_tail(d);assert (a,b)==(t['numerator'],t['denominator'])
 keys=list(idx[trials[0],2,False]['hits']); hits={k:sum(idx[t,2,False]['hits'][k] is True for t in trials) for k in keys}
 decision=outcome(d,list(hits.values()),True,sum(x['doubles'] for x in rows));
 result={'status':'PASS' if decision else 'STOP','test':t,'differences':d,'structure_hits':hits,'language_mean':{l:statistics.mean(idx[t,2,False]['S2']-idx[t,4,False]['S2'] for t in trials if idx[t,2,False]['language']==l) for l in ('en','fi')},'zero_doubles':sum(x['doubles'] for x in rows)==0,'independent_sign_subset':[a,b],'verified_windows':sum(valid),'rows_sha256':digest(G/'rows.json')}
 save(P/'RESULT.json',result);clock('analysis end');print(json.dumps(result))

if __name__=='__main__':
 command=sys.argv[1]
 if command=='first4':
  start=clock('first four start');trials=json.loads((P/'PROTOCOL.json').read_text())['trials'];p=produce(trials[:4],'first4');elapsed=clock('first four end')-start; forecast=elapsed*8;save(P/'RUNTIME_PILOT.json',{'seconds':elapsed,'conservative_forecast_seconds':forecast,'condition':'forecast <= 5400 and remaining >= forecast + 1200','pass':forecast<=5400 and 10800-clock('forecast check')>=forecast+1200});print(forecast)
 elif command=='remaining':
  clock('remaining start');assert json.loads((P/'RUNTIME_PILOT.json').read_text())['pass'];trials=json.loads((P/'PROTOCOL.json').read_text())['trials'];produce(trials[4:],'remaining28');clock('remaining end')
 elif command=='analyze': analyze()
 else:raise ValueError(command)
