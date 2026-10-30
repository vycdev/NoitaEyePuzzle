import os,sys,json,hashlib,random,re,subprocess,time,datetime
from pathlib import Path
from counter583 import count
P=Path(__file__).resolve().parent;G=P/'generated';F=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/lf4_k0_fresh_replication_20261030/generated/factory');M=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/natural_sharing_spectrum_unplanted_20261030/SOURCES.json')
books=json.loads(M.read_text()); texts=[]
for x in books:
 raw=(F/x['path']).read_bytes();assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256'];s=raw.decode('utf-8-sig');s=re.sub(r'^.*?\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n','',s,flags=re.I|re.S);s=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,flags=re.I)[0].upper();s=re.sub('[^A-Z]+' if x['language']=='en' else '[^A-ZÄÖÅ]+',' ',s).strip();assert hashlib.sha256(s.encode()).hexdigest()==x['normalized_sha256'];texts.append(s)
(P/'ALLOWLIST.json').write_text(json.dumps({'root':str(F),'books':books},indent=2)+'\n')
L=[98,102,117,101,136,123,118,119,113];protected=[25,25,25,6,10,6,21,21,21]
def opening(i,j):
 if i<3 and j<3:return 24
 if i>=3 and j>=3:
  if i in (6,7,8) and j in (6,7,8):return 20
  if i in (4,6,7,8) and j in (4,6,7,8):return 9
  return 5
 return 2
cuts={(i,j):opening(i,j) for i in range(9) for j in range(i+1,9)}
def jobs():
 out=[];ids=[583000000+i for i in range(100)];selected=[]
 for residue in [0,3,1,4,2,5,0,6]:selected.append(next(t for t in ids if t%9==residue and t not in selected))
 for t in selected:
  x=books[t%9];s=texts[t%9];r=random.Random(t);alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if x['language']=='fi' else '')+' ';starts=[r.randrange(len(s)-z+1) for z in L];a=[s[p:p+n] for p,n in zip(starts,L)]
  for group,k in [(list(range(9)),2),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20),([0,1,2],24)]:
   for i in group[1:]:a[i]=a[group[0]][:k]+a[i][k:]
  out.append({'trial':t,'language':x['language'],'book':x['book'],'starts':starts,'u3':[[alpha.index(c) for c in z] for z in a]})
 return out
start=time.monotonic();print('pilot start',datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True);js=jobs();(G/'pilot_jobs.json').write_text(json.dumps(js));env=os.environ.copy();env.update({'NOITA_DATA_ROOT':str(F),'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1','UV_THREADPOOL_SIZE':'1'});subprocess.run(['node',str(P/'generate583.cjs'),str(G/'pilot_jobs.json'),str(G/'pilot_packets.jsonl')],env=env,check=True);packets=[json.loads(z) for z in (G/'pilot_packets.jsonl').read_text().splitlines()];rows=[]
for x in packets:
 for src,fs in x['arms'].items():
  for fam,b in fs.items():
   for l in (16,24,32):rows.append(count(b,l,cuts,protected))
(G/'pilot_scores.json').write_text(json.dumps(rows));elapsed=time.monotonic()-start;forecast=elapsed*16
out={'status':'PASS' if forecast<5400 else 'BUDGET_STOP','blocks':8,'elapsed_seconds':elapsed,'twice_full_job_forecast_seconds':forecast,'forecast_limit_seconds':5400,'scope':'generation and carrier counters only; null, bootstrap and validation cost excluded, thus lower bound','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()};(P/'PILOT.json').write_text(json.dumps(out,indent=2)+'\n');print(out,flush=True)
