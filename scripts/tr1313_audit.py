"""Independent physical replay and compact TCREADERS artifact receipts."""
from tr1313_common import *
import numpy as np
def physical(packet,key,text):
 n=packet['n'];rs=key['readers'];q=key['q'];moves=key['T'];target=packet['ciphertext']
 if len(set(rs))!=27 or sorted(q)!=list(range(n)) or moves[0]!=list(range(n)):return False
 for j,t in enumerate(moves):
  if sorted(t)!=list(range(n)):return False
  seen=set();cycle_lengths=[]
  for r in range(n):
   if r in seen:continue
   v=r;length=0
   while v not in seen:seen.add(v);length+=1;v=t[v]
   if length>1:cycle_lengths.append(length)
  if sorted(cycle_lengths) not in ([],[3],[2,2]):return False
  if any((t[r]+1)%n==rs[j] for r in rs):return False
 for body,(pt,ct) in enumerate(zip(text,target)):
  if len(pt)!=len(ct):return False
  deck=q[:]
  for i,(x,y) in enumerate(zip(pt,ct)):
   if deck[rs[x]]!=y:return False
   if packet['crib'][body][i] is not None and x!=packet['crib'][body][i]:return False
   advanced=deck[1:]+deck[:1];deck=[advanced[v] for v in moves[x]]
 return True
def projection(p,key):
 n=p['n'];look={r:j for j,r in enumerate(key['readers'])};tables=np.load(G/f'lm_{p["language"]}.npz');out=[];hits=0;known=0;lm=0.;score=0.
 def lp(text,x):
  k=min(4,len(text)+1);return float(tables[f'lp{k}'][tuple(text[-(k-1):]+[x]) if k>1 else (x,)])
 for ct,crib in zip(p['ciphertext'],p['crib']):
  positions=[0]*n
  for r,g in enumerate(key['q']):positions[g]=r
  text=[]
  for y,forced in zip(ct,crib):
   r=positions[y];x=look.get(r)
   if x is None:score-=12.
   else:hits+=1
   if forced is not None:
    if r==key['readers'][forced]:known+=1;score+=20.
    else:d=abs(r-key['readers'][forced]);score-=.3*min(d,n-d)
    x=forced
   elif x is None:x=max(range(27),key=lambda v:lp(text,v))
   v=lp(text,x);lm+=v;score+=v;text.append(x)
   inv=[0]*n
   for u,v in enumerate(key['T'][x]):inv[v]=u
   positions=[inv[(v-1)%n] for v in positions]
  out.append(text)
 return dict(plaintext=out,lm=lm,objective=score,reader_hits=hits,crib_hits=known)
def archive():
 clock('audit_before');rows=read(R/'SUMMARY.json')['rows'];archives=[];checks=[]
 for row in rows:
  tag=row['tag'];ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');op=G/'outputs'/(tag+'.json');p=read(ip);ans=read(ap);out=read(op)
  seals=read(R/(row['seal']+'.json'));seal=next(v for v in seals['rows'] if v['tag']==tag);assert pin(op)==seal['output']
  if 'key' in out:
   replay=projection(p,out['key']);assert replay['plaintext']==out['plaintext']
   for k in ('lm','objective'):assert abs(replay[k]-out[k])<1e-7,(tag,k)
   for k in ('reader_hits','crib_hits'):assert replay[k]==out[k]
   certified=physical(p,out['key'],out['plaintext']);assert certified==out['certificate']==row['certified']
   truekey=dict(ans['key']);truekey.setdefault('readers',p['readers']);assert physical(dict(p,crib=[[None]*len(t) for t in p['crib']]),truekey,ans['plaintext'])
   correct=sum(x==y for a,b in zip(ans['plaintext'],out['plaintext']) for x,y in zip(a,b));assert correct==row['characters_correct'];assert row['success']==(certified and correct>=1007)
   rtruth=truekey['readers'];recovered=max(sum((x+h)%p['n']==y for x,y in zip(out['key']['readers'],rtruth)) for h in range(p['n']));assert recovered==row['readers_recovered_up_to_rotation']
   checks.append(dict(tag=tag,characters=sum(L),certified=certified,correct=correct,readers_up_to_rotation=recovered,status='PASS'))
  compact={k:v for k,v in out.items() if k!='plaintext'};a={k:v for k,v in ans.items() if k!='plaintext'}
  rp=R/('ARCHIVE_'+tag+'.json')
  write(rp,dict(tag=tag,input=pin(ip),answer=pin(ap),output=pin(op),input_without_crib={k:v for k,v in p.items() if k!='crib'},known_lengths=[sum(v is not None for v in t) for t in p['crib']],answer_without_text=a,selection_without_text=compact));archives.append(pin(rp))
 # Keys and ciphertext packets are compact; practice plaintext remains ignored.
 dump('ARCHIVE',dict(rows=archives,scope='Selected legal/invalid keys plus ciphertext packets and prefix lengths, no plaintext dumps; independent projection regenerates selections. Evaluator plaintext and supplied prefixes regenerate from public source seed.'))
 children=[json.loads(v) for v in (R/'CHILDREN.jsonl').read_text().splitlines()];launches=[v for v in children if v['event']=='launch'];reaps=[v for v in children if v['event']=='reap'];assert sorted(v['pid'] for v in launches)==sorted(v['pid'] for v in reaps)
 manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(v in p.relative_to(G).parts for v in ('cache','tmp')) and p.name not in ('start.log','follow.log','audit.log','restore.log')]
 dump('BULK_MANIFEST',dict(created_utc=utc(),files=manifest,total_bytes=sum(p['bytes'] for p in manifest),regenerate='PY=/Users/vycdev/eyeloop/venv/bin/python; PY -B scripts/tr1313_run.py start; PY -B scripts/tr1313_run.py follow; PY -B scripts/tr1313_audit.py (on a clean owned generated/tr1313 tree; preserve historical receipts). Selected-output restoration: PY -B scripts/tr1313_audit.py --restore.',dependencies=['Python3.12','numpy','scipy','Apple clang++ C++17'],public_source_receipt='RESERVATIONS1313.json; baseline1292 public source pins in results/tcdeck_1292_20261111/RESERVATIONS1292.json',scope='Only ignored task-owned generated/tr1313; cache and temporary probability controls omitted.'))
 dump('AUDIT',dict(status='PASS',utc=utc(),independent_physical_and_projection_checks=checks,characters=sum(v['characters'] for v in checks),selected_outputs=len(checks),children_launched=len(launches),children_reaped=len(reaps),nonzero_child_returncodes=[v for v in reaps if v['returncode']],awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),environment=dict(python=sys.version,executable=sys.executable,thread_env={k:os.environ.get(k) for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS')},temporary_root=str(G/'tmp')),no_eye_input_access=True))
 clock('audit_after');print('AUDIT PASS',len(checks),'outputs',sum(v['characters'] for v in checks),'characters',flush=True)
def restore():
 import urllib.request
 # Restore selected puzzle packets without another search, preserving all
 # existing historical receipts. The native progress/warm diagnostics need a
 # deterministic rerun; they are not fabricated by this selected-key replay.
 refs=[]
 if (R/'RESERVATIONS1313.json').exists():refs+=read(R/'RESERVATIONS1313.json')['books']
 refs+=read(ROOT/'results/tcdeck_1292_20261111/RESERVATIONS1292.json')['books']
 defs(ROOT/'scripts/tq1283_model.py',{'source','Union'},globals())
 for model in read(ROOT/'results/tcdeck_1292_20261111/LM.json')['models']:
  for field in ('native_table','tables'):
   src=ROOT/model[field]['path'];dst=G/src.name
   if not dst.exists():shutil.copyfile(src,dst)
   assert pin(dst)['sha256']==model[field]['sha256']
 def body_for(book):
  b=next(b for b in refs if b['id']==book);bp=ROOT/b['body']['path']
  if not bp.exists():
   req=urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (public prose puzzle replay)'})
   s=urllib.request.urlopen(req,timeout=40).read().decode('utf-8-sig')
   if b['id'].startswith('PG:'):
    lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);body=s[lo.end():hi.start()]
   else:
    ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n'
   # Never write another task's storage. Keep restored source under this task.
   bp=G/'books'/('restored_'+hashlib.sha256(b['id'].encode()).hexdigest()[:12]+'.txt');bp.write_text(body)
  assert hashlib.sha256(bp.read_bytes()).hexdigest()==b['body']['sha256'];return bp.read_text()
 for record in read(R/'ARCHIVE.json')['rows']:
  rec=read(ROOT/record['path']);assert pin(ROOT/record['path'])==record
  tag=rec['tag'];ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');op=G/'outputs'/(tag+'.json');p=rec['input_without_crib'];ans=rec['answer_without_text']
  pt=source(body_for(ans['book']),ans['seed'])[0];ans=dict(ans,plaintext=pt)
  supplied=source(body_for(ans['wrong_book']),ans['seed']+9*10**12)[0] if 'wrong_book' in ans else pt
  p=dict(p,crib=[[x if t<k else None for t,x in enumerate(row)] for row,k in zip(supplied,rec['known_lengths'])]);out=rec['selection_without_text']
  if 'key' in out:out=dict(out,plaintext=projection(p,out['key'])['plaintext'])
  for path,obj,expected in ((ip,p,rec['input']),(ap,ans,rec['answer']),(op,out,rec['output'])):
   if not path.exists():write(path,obj)
   assert pin(path)==expected
 print('Selected input/answer/output exact restoration PASS; no solver search.')
if __name__=='__main__':
 if '--restore' in sys.argv:restore()
 else:archive()
