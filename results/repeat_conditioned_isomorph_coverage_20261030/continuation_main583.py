import os,json,hashlib,random,subprocess,time,datetime,math,itertools,statistics
from pathlib import Path
from scipy.stats import spearmanr
from counter583 import count
P=Path(__file__).resolve().parent;G=P/'generated'/'continuation';F=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/lf4_k0_fresh_replication_20261030/generated/factory')
L=[98,102,117,101,136,123,118,119,113];protect=[25,25,25,6,10,6,21,21,21]
def opening(i,j):
 if i<3 and j<3:return 24
 if i>=3 and j>=3:
  if i in (6,7,8) and j in (6,7,8):return 20
  if i in (4,6,7,8) and j in (4,6,7,8):return 9
  return 5
 return 2
cuts={(i,j):opening(i,j) for i in range(9) for j in range(i+1,9)}
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 t=datetime.datetime.now(datetime.timezone.utc);assert (t-datetime.datetime.fromisoformat('2026-10-30T07:56:43+00:00')).total_seconds()<10800
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':t.isoformat()})+'\n')
def inputs():
 import re
 out=[]
 for x in json.loads((P/'ALLOWLIST.json').read_text())['books']:
  raw=(F/x['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==x['sha256'];s=raw.decode('utf-8-sig');s=re.sub(r'^.*?\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n','',s,flags=re.I|re.S);s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,flags=re.I)[0].upper();s=re.sub('[^A-Z]+' if x['language']=='en' else '[^A-ZÄÖÅ]+',' ',s).strip();assert hashlib.sha256(s.encode()).hexdigest()==x['normalized_sha256'];out.append((x,s))
 return out
def jobs():
 books=inputs();used=set();out=[]
 for k in range(32):
  for residue in (k%3,3+k%6):
   t=next(x for x in range(583400000,583401000) if x%9==residue and x not in used);used.add(t);info,s=books[residue];r=random.Random(t);alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if info['language']=='fi' else '')+' ';starts=[r.randrange(len(s)-v+1) for v in L];a=[s[p:p+n] for p,n in zip(starts,L)]
   for group,z in [(list(range(9)),2),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20),([0,1,2],24)]:
    for i in group[1:]:a[i]=a[group[0]][:z]+a[i][z:]
   out.append({'trial':t,'language':info['language'],'book':info['book'],'starts':starts,'u3':[[alpha.index(c) for c in text] for text in a]})
 return out
def generate(js,tag):
 save(G/(tag+'_jobs.json'),js);env=os.environ.copy();env.update({'NOITA_DATA_ROOT':str(F),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1','UV_THREADPOOL_SIZE':'1'});subprocess.run(['node',str(P/'generate583.cjs'),str(G/(tag+'_jobs.json')),str(G/(tag+'_packets.jsonl'))],check=True,env=env);return [json.loads(s) for s in (G/(tag+'_packets.jsonl')).read_text().splitlines()]
def null(b,seed):
 r=random.Random(seed);out=[];attempts=[]
 for i,x in enumerate(b):
  tail=x[protect[i]:]
  for a in range(1,10001):
   r.shuffle(tail);s=x[:protect[i]]+tail
   if all(s[j]!=s[j-1] for j in range(1,len(s))):break
  else:raise RuntimeError('null cap exhausted '+str((seed,i)))
  out.append(s);attempts.append(a)
 return out,attempts
def sharing(b):
 marks=[set() for x in b]
 for i,j in itertools.combinations(range(9),2):
  cut=cuts[i,j]; index={}
  for p in range(cut,len(b[j])-15):index.setdefault(tuple(b[j][p:p+16]),[]).append(p)
  for p in range(cut,len(b[i])-15):
   for q in index.get(tuple(b[i][p:p+16]),[]):marks[i].update(range(p,p+16));marks[j].update(range(q,q+16))
 return sum(map(len,marks))/1027
def slim(c):return {k:v for k,v in c.items() if k not in ('unions','raw_unions')}
def score(x,slow=False):
 rows=[]
 for source,arms in x['arms'].items():
  sharing16=sharing(x['pt'][source])
  for fam,b in arms.items():
   n,attempts=null(b,x['trial']*13+(0 if source=='factory' else 3)+(0 if fam=='K0' else 1))
   for kind,body in [('carrier',b),('null',n)]:
    vals={str(l):slim(count(body,l,cuts,protect,slow=slow)) for l in (16,24,32)}
    rows.append({'trial':x['trial'],'language':x['language'],'book':x['book'],'source':source,'family':fam,'kind':kind,'plaintext16':sharing16,'null_attempts':attempts if kind=='null' else None,'lengths':vals})
 return rows
def qr(v):
 a=sorted(v);return [a[max(0,math.ceil(len(a)*p)-1)] for p in (.025,.5,.975)] if a else None
def rho(a,b):
 x=float(spearmanr(a,b).statistic);return x if math.isfinite(x) else None
def summary(rows):
 out={};r=random.Random(583200000)
 for source in ('factory','U3'):
  for fam in ('K0','TC6'):
   for kind in ('carrier','null'):
    rs=[x for x in rows if (x['source'],x['family'],x['kind'])==(source,fam,kind)];key='/'.join((source,fam,kind));a={}
    for length in ('16','24','32'):
     rr=[x['lengths'][length] for x in rs]; metrics={'conditioned':[x['conditioned_positions']/x['denominator'] for x in rr],'raw':[x['raw_positions']/x['denominator'] for x in rr],'rate':[x['match_rate'] for x in rr if x['match_rate'] is not None],'eligible_pairs':[x['eligible_pairs'] for x in rr]};a[length]={k:{'band':qr(v),'median_bootstrap_95':qr([statistics.median([v[r.randrange(len(v))] for _ in v]) for _ in range(1000)])[::2] if v else None,'n':len(v)} for k,v in metrics.items()};a[length]['strata']={k:[sum(x['strata'][k][j] for x in rr) for j in (0,1)] for k in ('3-4','5-7','8+')}
    vals=[x['lengths']['24']['conditioned_positions']/867 for x in rs];shares=[x['plaintext16'] for x in rs];cor=rho(shares,vals);boots=[]
    for _ in range(1000):
     idx=[r.randrange(len(rs)) for i in rs];v=rho([shares[i] for i in idx],[vals[i] for i in idx]);
     if v is not None:boots.append(v)
    a['rho']={'value':cor,'bootstrap_95':qr(boots)[::2] if boots else None};a['splits']={str(k)+':'+str(v):{'n':len(sub),'conditioned24':qr([x['lengths']['24']['conditioned_positions']/867 for x in sub]),'raw24':qr([x['lengths']['24']['raw_positions']/867 for x in sub])} for k in ('language','book') for v in sorted({x[k] for x in rs}) for sub in [[x for x in rs if x[k]==v]]};out[key]=a
 out['proxy_supported']=all(out['factory/'+f+'/carrier']['rho']['value'] is not None and out['factory/'+f+'/carrier']['rho']['value']>=.30 and out['factory/'+f+'/carrier']['rho']['bootstrap_95'][0]>0 for f in ('K0','TC6'))
 return out
if __name__=='__main__':
 clock('continuation main begin');t=time.monotonic();js=jobs();packets=generate(js,'main');rows=[y for x in packets for y in score(x)];save(G/'rows.json',rows);clock('continuation main packet and score complete');result=summary(rows);save(G/'SUMMARY.json',result);clock('continuation synthetic summary sealed');print('main seconds',time.monotonic()-t,flush=True)
