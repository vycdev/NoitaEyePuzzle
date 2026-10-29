import os
for x in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[x]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import sys,json,hashlib,time,datetime,subprocess,math,statistics,random
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; GEN=P/'generated'; REF=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029'); START=datetime.datetime.fromisoformat('2026-10-29T14:12:45+00:00'); END=START.timestamp()+10800
sys.path.insert(0,str(P)); import step126_independent as I
sys.path.insert(0,str(ROOT/'scripts'));import marathon8b_card_20261029 as C
from scipy.stats import beta
OPEN=[24,24,24,5,9,5,20,20,20]; PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def save(name,obj): (P/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); rec={'stage':stage,'utc':now.isoformat(),'awake_seconds_conservative':elapsed,'remaining':10800-elapsed}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
 print(rec,flush=True)
 if elapsed>=10800:raise RuntimeError('cap')
def sha(path):
 b=Path(path).read_bytes();return {'path':str(path),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def rows(p):
 with open(p) as f:
  for line in f:yield json.loads(line)
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [v for pair in zip(*a) for v in pair]
def jobs(base,n):return [dict(m=16,level=l,c=(.015673386 if l else 0),trial=t) for t in balanced(base,n) for l in (3,0)]
def gen(name,j,namespace):
 path=GEN/(name+'_jobs.json');path.write_text(json.dumps(j));out=GEN/(name+'_packets.jsonl');env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONPYCACHEPREFIX=str(GEN/'pycache'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'step126_rebuild.cjs'),'run',str(path),str(out),str(namespace),str(END)],cwd=ROOT,env=env,check=True,timeout=max(1,END-time.time()))
 return out
def mechanical(q):
 k=q['key']; read=k['read'];assert len(set(read))==len(read);assert len(k['deck'])==len(set(k['deck']))==83
 if q['level']:
  F=set(k['regionF']);N=set(k['regionN']);assert len(F)==41 and len(N)==42 and not F&N and set(read)<=F
  assert {k['deck'][i] for i in F}==set(k['favorites'])
  for a,U in enumerate(k['actions']):
   T=list(range(83))
   for x,y in k['pairs'][a]:T[x],T[y]=T[y],T[x]
   assert U==[k['S'][x] for x in T] and set(U)==set(range(83)) and all(U[r]!=read[a] for r in read)
 assert I.decode(q)==q['pt']; assert [len(s) for s in q['S']]==[98,102,117,101,136,123,118,119,113]
 assert [I.lcp(q['S'][i],q['S'][j]) for i in range(9) for j in range(i+1,9)]==PREFIX
 assert all(x!=y for s in q['S'] for x,y in zip(s,s[1:]));assert all(t['guards']==0 for t in q['trace'])
def score(q):
 mechanical(q); x,_=C.score(q); x.update(I.measure(q,OPEN)); x.update(trial=q['trial'],language=q['language'],book=q['book']['id'],level=q['level']);return x
def replay():
 manifest=json.loads((REF/'GENERATED_MANIFEST.json').read_text()); pins={Path(v['path']).name:v for v in manifest['files']}; selected=[]
 for file,l,need in [('confirm_packets.jsonl',3,16),('pilot_packets.jsonl',0,8)]:
  pin=pins[file];actual=sha(REF/'generated'/file);assert actual['sha256']==pin['sha256'] and actual['bytes']==pin['bytes'];
  selected += [q for q in rows(actual['path']) if q['m']==16 and q['level']==l][:need]
 assert len(selected)==24
 j=[{k:q[k] for k in ('m','level','c','trial')} for q in selected];fresh=list(rows(gen('replay',j,109000000)));diff=[];maxerr=0
 for old,new in zip(selected,fresh):
  keys=['key','S','pt','H','key_hash','source_hash','trace','book'];bad=[k for k in keys if old[k]!=new[k]]
  try:
   mechanical(new);a=I.measure(new,OPEN);b=I.measure(old,OPEN); sc,_=C.score(new);sc0,_=C.score(old);assert sc['hits']==sc0['hits'];
   for k in a:
    if a[k] is not None:maxerr=max(maxerr,abs(a[k]-b[k]))
   for k in ('b','C6'):
    maxerr=max(maxerr,abs(a[k]-old['values'][k]))
  except Exception as e:bad.append(repr(e))
  if bad:diff.append({'trial':old['trial'],'fields':bad})
 save('REPLAY.json',{'count':len(selected),'TC':16,'uniform':8,'differences':diff,'maximum_scalar_difference':maxerr,'saved_packet_pins':[pins['confirm_packets.jsonl'],pins['pilot_packets.jsonl']]});assert not diff and maxerr<=1e-9

def collect(path,name):
 result=[]
 for q in rows(path): result.append(score(q))
 with (GEN/(name+'_scores.jsonl')).open('w') as f:
  for x in result:f.write(json.dumps(x)+'\n')
 return result
def permutation(d,seed):
 r=random.Random(seed);obs=sum(d);n=0
 for _ in range(9999):
  v=sum(x if r.getrandbits(1) else -x for x in d);n+=v>=obs-1e-12
 return (n+1)/10000

def summarize(xs):
 n=len(xs);card=C.summarize(xs)
 def dist(k):
  a=sorted(x[k] for x in xs if x[k] is not None);return {'median':statistics.median(a),'central95':[a[math.ceil(.025*len(a))-1],a[math.ceil(.975*len(a))-1]]}
 corners=sum(x['b']>=110.904 and x['S2']<=66 for x in xs);triples=sum(x['b']>=110.904 and x['S2']<=66 and x['C6']>=32.5091324 for x in xs)
 def ci(k):return [0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)]
 return {'n':n,'card':card,'S2':dist('S2'),'C6':dist('C6'),'E8':dist('E8'),'corner':corners,'corner_ci':ci(corners),'triple':triples,'triple_ci':ci(triples),'E8_le_0.227':sum(x['E8'] is not None and x['E8']<=.227 for x in xs),'E8_le_15_66':sum(x['E8'] is not None and x['E8']<=15/66 for x in xs),'exact_b_corner':sum(x['b']>=110.9041095890411 and x['S2']<=66 for x in xs),'exact_C6_triple':sum(x['b']>=110.9041095890411 and x['S2']<=66 and x['C6']>=32.509132420091 for x in xs)}

def main():
 clock('before replay');replay();clock('after replay before pilot');t=time.monotonic();p=collect(gen('pilot',jobs(113020000,64),113000000),'pilot');tc=[x for x in p if x['level']==3];ct=[x for x in p if x['level']==0];assert len(tc)==len(ct)==64 and all(a['trial']==b['trial'] for a,b in zip(tc,ct));pv={k:permutation([a[k]-b[k] for a,b in zip(tc,ct)],113090000+i) for i,k in enumerate(['b','C6'])};hits={k:sum(x['hits'][k] is True for x in tc) for k in C.THRESHOLDS};passed=all(v<.01 for v in pv.values()) and all(v>=7 for v in hits.values());save('PILOT.json',{'n_per_arm':64,'paired_permutation_p':pv,'structure':hits,'mechanical':128,'elapsed_seconds':time.monotonic()-t,'PASS':passed});clock('after pilot');
 if not passed:return
 clock('before confirmation'); path=gen('confirm',jobs(113200000,256),113000000);v=collect(path,'confirm');save('SEAL.json',{'packet':sha(path),'scores':sha(GEN/'confirm_scores.jsonl'),'sealed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});clock('confirmation sealed before aggregation');tc=[x for x in v if x['level']==3];ctrl=[x for x in v if x['level']==0];out={'TC':summarize(tc),'control':summarize(ctrl),'language':{k:summarize([x for x in tc if x['language']==k]) for k in ['en','fi']},'leave_one_book_out':{str(k):summarize([x for x in tc if x['book']!=k]) for k in sorted(set(x['book'] for x in tc))}}
 packets=[q for q in rows(path) if q['level']==3];cross=[];sh=[];attempt=[]
 for q in packets:
  k=q['key'];F=set(k['regionF']);cross.append(sum((x in F)!=(y in F) for ps in k['pairs'] for x,y in ps));sh.append(len(k['shuffleCross']));attempt.extend(k['attempts'])
 out['key_prior']={'accepted_letter_transposition_cross_count':{'min':min(cross),'median':statistics.median(cross),'max':max(cross),'total_denominator_per_key':len(packets[0]['key']['read'])*16},'common_shuffle_cross_count':{'min':min(sh),'median':statistics.median(sh),'max':max(sh),'zero':sh.count(0),'n':len(sh),'zero_ci': [beta.ppf(.025,sh.count(0),len(sh)-sh.count(0)+1) if sh.count(0) else 0,beta.ppf(.975,sh.count(0)+1,len(sh)-sh.count(0)) if sh.count(0)<len(sh) else 1]},'accepted_attempts_max':max(attempt)};save('CONFIRM.json',out);clock('after confirmation aggregation')
 # 32 physical decodes and independent numerical checks; seed replay re-generates first 8 pairs.
 sample=packets[:32];err=0
 for q in sample:
  mechanical(q);a=I.measure(q,OPEN);sc,_=C.score(q)
  for k in ('flatness','b','bc','T_b','T_bc','EW_b'):err=max(err,abs(a[k]-sc[k]))
  err=max(err,abs(a['b']-q['values']['b']),abs(a['C6']-q['values']['C6']))
 replayed=list(rows(gen('seed_replay',[{k:q[k] for k in ('m','level','c','trial')} for q in sample[:8]],113000000)));assert all(a['key']==b['key'] and a['S']==b['S'] and a['pt']==b['pt'] for a,b in zip(sample,replayed));assert err<=1e-9
 save('VALIDATION.json',{'independent_physical_decodes':len(sample),'seed_replays':len(replayed),'max_scalar_difference':err,'mechanical_packets':len(v)+len(p),'guard_firings':0,'doubles':0});clock('after validation')
if __name__=='__main__':main()
