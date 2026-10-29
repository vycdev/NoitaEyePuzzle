import os
for v in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[v]='1'
import collections,datetime as dt,hashlib,json,math,random,re,statistics,subprocess,time
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';P=json.loads((O/'PROTOCOL.json').read_text());ROOT=O.parents[1]
for k,v in [('TMPDIR','tmp'),('XDG_CACHE_HOME','cache'),('PYTHONPYCACHEPREFIX','pycache')]:
 (G/v).mkdir(exist_ok=True);os.environ[k]=str(G/v)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
CP=[[999 if i==j else 0 for j in range(9)] for i in range(9)];at=0
for i in range(9):
 for j in range(i+1,9):CP[i][j]=CP[j][i]=PREFIX[at];at+=1
OPEN=[24,24,24,5,9,5,20,20,20]
reads={}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 p=Path(p);b=p.read_bytes();reads[str(p)]={'path':str(p),'bytes':len(b),'sha256':sha(b)};return b

def dump(n,v):
 b=(json.dumps(v,indent=2,allow_nan=False)+'\n').encode();(O/n).write_bytes(b)

def clock(s):
 now=dt.datetime.now(dt.timezone.utc);base=json.loads((O/'CLOCK.jsonl').read_text().splitlines()[0]);charge=max((now-dt.datetime.fromisoformat(P['start_utc'])).total_seconds(),base['charged_seconds']+time.monotonic()-base['monotonic']);v={'stage':s,'utc':now.isoformat(),'charged_seconds':charge}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(v)+'\n')
 print(json.dumps(v),flush=True)
 if charge>11700:raise RuntimeError('research reserve reached')

def seed(stage,i,stream):return int.from_bytes(hashlib.sha256(json.dumps([104000000,stage,i,stream],separators=(',',':')).encode()).digest()[:8],'big')

def normal(b,lang):
 s=b.decode('utf8');a=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
 if a:s=s[a.end():]
 e=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
 if e:s=s[:e.start()]
 return re.sub('[^A-Z'+('ÄÖÅ' if lang=='fi' else '')+']+',' ',s.upper()).strip()
books=[]
for d in P['inputs']['books']:
 b=read(Path(P['inputs']['public_books_root'])/d['path']);assert sha(b)==d['sha256'] and len(b)==d['bytes'];books.append({**d,'text':normal(b,d['language'])})

def auc(y,p):
 pos=sum(y);neg=len(y)-pos
 if not pos or not neg:return None
 order=sorted(range(len(y)),key=p.__getitem__);s=0.;a=0
 while a<len(order):
  b=a+1
  while b<len(order) and p[order[b]]==p[order[a]]:b+=1
  s+=(a+b+1)/2*sum(y[i] for i in order[a:b]);a=b
 return (s-pos*(pos+1)/2)/(pos*neg)

def language_model(plant):
 bs=[b for b in books if b['language']==plant['language'] and b['book']!=plant['book']['id']];assert bs and all(b['book']!=plant['book']['id'] for b in bs)
 alpha=plant['alphabet'];A=len(alpha);counts=[1]*(A*A);uni=[1]*A
 for b in bs:
  codes=[alpha.index(ch) for ch in b['text']]
  for x in codes:uni[x]+=1
  for x,y in zip(codes,codes[1:]):counts[x*A+y]+=1
 lm=[]
 for a in range(A):
  total=sum(counts[a*A:(a+1)*A]);lm.extend(math.log(v/total) for v in counts[a*A:(a+1)*A])
 return bs,lm,uni

def init(plant,mode,fitid,bs,uni):
 r=random.Random(seed('init',plant['trial'],f'{mode}:{fitid}'));A=len(plant['alphabet']);lengths=list(map(len,plant['pt']));L=max(lengths);source=bs[r.randrange(len(bs))];start=r.randrange(len(source['text'])-L);base=[plant['alphabet'].index(c) for c in source['text'][start:start+L]]
 pt=[base[:n] for n in lengths];group=[[-1]*n for n in lengths];ng=0
 if mode=='K':
  pt=[a[:] for a in plant['pt']]
  for i,n in enumerate(lengths):
   for t in range(n):group[i][t]=ng;ng+=1
 elif mode=='E':
  for t in range(L):
   gs={}
   for i,n in enumerate(lengths):
    if t<n:gs.setdefault(plant['pt'][i][t],[]).append(i)
   used=set()
   for j,indices in enumerate(gs.values()):
    choices=[a for a in range(A) if a not in used];v=base[t] if j==0 else r.choices(choices,weights=[uni[a] for a in choices])[0];used.add(v)
    for i in indices:pt[i][t]=v;group[i][t]=ng
    ng+=1
 else:
  for i,n in enumerate(lengths):
   for t in range(OPEN[i]+1,n):
    if r.random()<.12:
     v=r.randrange(A-1);pt[i][t]=v+(v>=pt[i][t])
  # Exact historical opening-tree constraints; unrelated branches may coincide later.
  for t in range(25):
   done=set()
   for i in range(9):
    if i in done:continue
    parent=[j for j in range(9) if CP[i][j]>=t];done.update(parent);kids=[];seen=set()
    for a in parent:
     if a in seen:continue
     g=[j for j in parent if CP[a][j]>t];seen.update(g);kids.append(g)
    vals=r.sample(range(A),len(kids)) if len(kids)>1 else [pt[parent[0]][t]]
    for g,v in zip(kids,vals):
     for j in g:pt[j][t]=v
  for t in range(L):
   done=set()
   for i,n in enumerate(lengths):
    if t>=n or i in done:continue
    g=[j for j in range(9) if t<lengths[j] and CP[i][j]>t] if t<=24 else [i]
    done.update(g)
    for j in g:group[j][t]=ng
    ng+=1
 assert all(v>=0 for g in group for v in g)
 for i in range(9):
  for j in range(i+1,9):
   d=next((t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b),min(lengths[i],lengths[j]));assert d==CP[i][j]
 return pt,group,ng,{'book':source['book'],'start':start,'model_books':[b['book'] for b in bs],'plant_book_excluded':True}

def coordinates(k):
 cyc=[0]
 for _ in range(82):cyc.append(k['S'][cyc[-1]])
 assert len(set(cyc))==83 and k['S'][cyc[-1]]==0
 pos={x:i for i,x in enumerate(cyc)};inv=[0]*83
 for i,v in enumerate(k['S']):inv[v]=i
 ts=[[pos[inv[u[cyc[x]]]] for x in range(83)] for u in k['actions']]
 return ts,[[[pos[x],pos[y]] for x,y in a] for a in k['true_swaps']], [pos[x] for x in k['read']]

def recovery(plant,result):
 k={**plant['key'],'true_swaps':plant['true_swaps']};true,edges,reads_true=coordinates(k);A=len(true);pred=[]
 for es in result['best_swaps']:
  t=list(range(83))
  for x,y in es:t[x],t[y]=t[y],t[x]
  pred.append(t)
 best=None
 for rot in range(83):
  hit=total=0;edge=0;exact=0;correct_read=0;changed=changed_hit=0
  for a in range(A):
   equal=all(pred[a][(x+rot)%83]==(true[a][x]+rot)%83 for x in range(83));exact+=equal
   tr=collections.Counter(tuple(sorted(((x+rot)%83,(y+rot)%83))) for x,y in edges[a]);pr=collections.Counter(tuple(sorted(e)) for e in result['best_swaps'][a]);overlap=sum((tr&pr).values());edge+=8 if equal else overlap
   for x in range(83):
    v=pred[a][(x+rot)%83]==(true[a][x]+rot)%83;hit+=v;total+=1
    if true[a][x]!=x:changed+=1;changed_hit+=v
   correct_read+=result['best_read'][a]==(reads_true[a]+rot)%83
  row={'equivalence_adjusted_swap_fraction':edge/(8*A),'exact_action_fraction':exact/A,'changed_site_map_fraction':changed_hit/max(1,changed),'all_site_map_fraction':hit/total,'reader_fraction':correct_read/A,'rotation':rot}
  if best is None or (row['equivalence_adjusted_swap_fraction'],row['exact_action_fraction'])>(best['equivalence_adjusted_swap_fraction'],best['exact_action_fraction']):best=row
 return best

plants=[json.loads(s) for s in read(G/'plants.jsonl').decode().splitlines()];assert len(plants)==8
pinpaths=[O/'solver.cpp',G/'solver',O/'pilot_run.py',O/'PROTOCOL.json',O/'PROTOCOL.sha256',G/'plants.jsonl']
pins=[{'path':str(p),'bytes':len(read(p)),'sha256':reads[str(p)]['sha256']} for p in pinpaths]
assert not (O/'SOLVER_COMMITMENT.json').exists();dump('SOLVER_COMMITMENT.json',{'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'files':pins,'fit_cap_seconds':6,'before_first_fit':True,'implementation_detail':'balanced training accuracy +.001 mean LOBO bigram logprob; 256proposal restarts; top8 distinct training models; no evaluation target or true key passed to solver; fixed method per real/null; early stop per protocol'})
rows=[];fits=[];begin=time.monotonic();clock('stage3_before_futility')

def run_mode(plant,mode):
 clock(f"stage3_plant_{plant['i']}_{mode}_before");bs,lm,uni=language_model(plant);r=random.Random(seed('split',plant['trial'],'shared'));pairdata=[];all_y=[];test=[];mask=[];equality=[]
 for i in range(9):
  for j in range(i+1,9):
   d=CP[i][j];n=min(len(plant['pt'][i]),len(plant['pt'][j]));ys=[int(plant['ct'][i][t]==plant['ct'][j][t]) for t in range(d+1,n)];tr=set(r.sample(range(len(ys)),3*len(ys)//4));flags=[k in tr for k in range(len(ys))];pairdata.append((i,j,d,n,ys,flags));all_y.extend(ys);mask.extend(flags);equality.extend(int(plant['pt'][i][t]==plant['pt'][j][t]) for t in range(d+1,n));test.extend(not x for x in flags)
 assert len(pairdata)==36
 results=[]
 for fitid in range(20):
  clock(f"stage3_{plant['i']}_{mode}_{fitid}_before");pt,groups,ng,model_desc=init(plant,mode,fitid,bs,uni);targets=[];train=[];null=random.Random(seed('null',plant['trial'],f'{mode}:{fitid}'))
  for i,j,d,n,ys,flags in pairdata:
   y=ys[:]
   if fitid:null.shuffle(y)
   assert sum(y)==sum(ys)
   targets.extend(y);train.append([v if flag else -1 for v,flag in zip(y,flags)])
  inp=G/f"fit_{plant['i']}_{mode}_{fitid}.txt";out=G/f"fit_{plant['i']}_{mode}_{fitid}.json"
  lines=[f"{len(plant['alphabet'])} {'KEU'.index(mode)} 6 {seed('solver',plant['trial'],f'{mode}:{fitid}')}",' '.join(map(str,map(len,pt)))]
  lines.extend(' '.join(map(str,a)) for a in pt);lines.append(str(ng));lines.extend(' '.join(map(str,a)) for a in groups);lines.append(' '.join(map(str,lm)));lines.append('36')
  for (i,j,d,n,ys,flags),labels in zip(pairdata,train):lines.append(f'{i} {j} {d} {n} '+' '.join(map(str,labels)))
  inp.write_text('\n'.join(lines)+'\n');started=time.monotonic();subprocess.run([str(G/'solver'),str(inp),str(out)],check=True,timeout=30);wall=time.monotonic()-started
  b=out.read_bytes();sealed={'plant':plant['i'],'mode':mode,'fit':fitid,'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'sha256':sha(b),'bytes':len(b),'input_sha256':sha(inp.read_bytes())}
  with (O/'OUTPUT_SEALS.jsonl').open('a') as f:f.write(json.dumps(sealed)+'\n')
  z=json.loads(b);assert z['physical_prediction_check'] and z['legal_all_pool'] and len(z['predictions'])==len(targets)
  yy=[v for v,t in zip(targets,test) if t];pp=[v for v,t in zip(z['predictions'],test) if t];score=auc(yy,pp)
  acc=recovery(plant,z) if fitid==0 else None
  row={'plant':plant['i'],'mode':mode,'fit':fitid,'auc':score,'wall_seconds':wall,'native_seconds':z['seconds'],'evaluations':z['evaluations'],'training_balanced_accuracy':z['best_training_balanced_accuracy'],'proposals':z['proposals'],'physical_prediction_check':True,'action_recovery':acc,'language_model':model_desc,'output_sha256':sealed['sha256']}
  fits.append(row);results.append(row);dump('PILOT_CHECKPOINT.json',{'completed_plant_modes':rows,'fits':fits});clock(f"stage3_{plant['i']}_{mode}_{fitid}_checkpoint")
 real=results[0];nulls=[v['auc'] for v in results[1:]];success=real['auc'] is not None and all(v is not None and real['auc']>v for v in nulls)
 result={'plant':plant['i'],'trial':plant['trial'],'book':plant['book']['id'],'language':plant['language'],'mode':mode,'success':success,'real_heldout_AUC':real['auc'],'null_median_AUC':statistics.median(v for v in nulls if v is not None),'null_max_AUC':max(v for v in nulls if v is not None),'null_AUCs':nulls,'action_recovery':real['action_recovery'],'total_wall_seconds':sum(v['wall_seconds'] for v in results),'real_wall_seconds':real['wall_seconds'],'heldout_positions':sum(test),'train_positions':sum(mask),'nulls':19}
 rows.append(result);dump('PILOT_CHECKPOINT.json',{'completed_plant_modes':rows,'fits':fits});clock(f"stage3_plant_{plant['i']}_{mode}_checkpoint");print(json.dumps(result),flush=True)
 return success

first=[run_mode(plants[i],'K') for i in range(2)];stopped=not any(first)
if not stopped:
 for i in range(2,8):run_mode(plants[i],'K')
 for mode in 'EU':
  for plant in plants:run_mode(plant,mode)
summary={}
for mode in 'KEU':
 rs=[r for r in rows if r['mode']==mode];summary[mode]={'run':len(rs),'successes':sum(r['success'] for r in rs),'planned':8,'median_real_AUC':statistics.median(r['real_heldout_AUC'] for r in rs) if rs else None,'median_null_AUC':statistics.median(v for r in rs for v in r['null_AUCs']) if rs else None,'median_swap_recovery_fraction':statistics.median(r['action_recovery']['equivalence_adjusted_swap_fraction'] for r in rs) if rs else None}
reading='NO TRACTION' if stopped or summary['K']['successes']<6 else 'PROMISING' if summary['E']['successes']>=4 else 'KNOWN-TEXT ONLY'
dump('PILOT.json',{'reading':reading,'futility_stopped':stopped,'summary':summary,'rows':rows,'fits':fits,'seconds':time.monotonic()-begin,'recovery_metric':'Maximum over common83ring rotations. Match unordered generating swap edges per letter, credit all8 when finalT is identical despite factorization. This is a diagnostic overlap, not identified key bits; exact_action_fraction and changed_site_map_fraction also reported. Reflection does not preserve canonical S=+1 so is not a permitted equivalence.','blinding_scope':'Solver files omit true key and all heldout return labels. Each output sealed before test-AUC and true-key grading. This is a partial-information feasibility study, not a recovery-gate cohort.','U_scope':'U uses only training aligned equality observations from ciphertext; other ciphertext relations are deliberately discarded; heldout equality labels withheld.'})
dump('PILOT_IO.json',{'files':list(reads.values()),'book_own_excluded_for_every_model':True,'heldout_labels_in_solver_input':False,'true_key_in_solver_input':False})
clock('stage3_after')
