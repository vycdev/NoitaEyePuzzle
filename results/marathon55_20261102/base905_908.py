"""Step905 stages0-4, synthetic only; one worker, one-thread libraries."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[name]='1'
import sys,json,time,datetime,hashlib,math,random,collections,itertools,ctypes as C,types,copy,subprocess,statistics
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
from counter905 import *
OFF=[sum(L[:i])for i in range(9)]
OPEN=[max(f for i,j,f in TREE if b in (i,j))for b in range(9)]
START=datetime.datetime.fromisoformat('2026-11-02T13:10:08+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def write(p,x):Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def seed(*x):return int(digest([905,*x])[:16],16)
BUILD_ROUND=2 # two bounded construction repairs; final controls use fresh seeds
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);r=dict(stage=stage,utc=now.isoformat(),awake_seconds=(now-START).total_seconds(),**kw)
 assert r['awake_seconds']<14400,'four hour task cap'
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(r)+'\n')
 write(G/'checkpoint.json',r);print(canon(r),flush=True);return r
PINS={}
def relocate(name,path,common):
 p=ROOT/path;PINS[path]=sha(p);mod=types.ModuleType(name);mod.__file__=str(D/p.name);sys.modules[name]=mod
 for n in ('common878','common879'):sys.modules[n]=common
 exec(compile(p.read_bytes(),str(p),'exec'),mod.__dict__);return mod
def setup():
 global IA,K,DEC,SB,COMMON
 COMMON=types.ModuleType('common905');COMMON.__dict__.update(globals());COMMON.G=G;COMMON.D=D
 for src,out in [('results/threaded_ancestry_20261102/native879.cpp','native879.dylib'),('results/marathon52_20261102/source_native878.cpp','source878.dylib')]:
  PINS[src]=sha(ROOT/src)
  if not (G/out).exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/src),'-o',str(G/out)],check=True)
 IA=relocate('IA905','results/threaded_ancestry_20261102/codec878.py',COMMON)
 K=relocate('K905','results/threaded_ancestry_20261102/laws879.py',COMMON)
 DEC=relocate('DEC905','results/threaded_ancestry_20261102/decoder879.py',COMMON)
 SB=relocate('SB905','results/threaded_ancestry_20261102/sb878.py',COMMON)
 SB.BOOKPATH=ROOT/'results/eye_map_source_20261030/generated/books.json';PINS[str(SB.BOOKPATH.relative_to(ROOT))]=sha(SB.BOOKPATH)
 SB.plan=lambda:SB.PLAN if SB.PLAN is not None else (_ for _ in ()).throw(PermissionError('explicit synthetic plan only'))
 # The source keeps the historical885 seed convention, not an accidental905 alias.
 SB.seed=lambda *tags:int.from_bytes(hashlib.sha256(canon([885,*tags]).encode()).digest()[:8],'little')
 write(D/'INPUT_PINS.json',PINS)
def make_key(machine,A,trial):
 k=IA.make_key(trial,A)
 if machine=='I_ARC':k.update(kind='IRREG',guard=False,window=3,form=0,spare=next(p for p in range(83)if p not in k['read']))
 else:
  rng=random.Random(seed('K-regions',trial,A));extra=[p for p in range(83)if p not in k['read']];rng.shuffle(extra)
  b=dict(deck=k['deck'],read=k['read'],S=k['S'],regionF=k['read']+extra[:41-A],regionN=extra[41-A:],factor='111' if machine=='W_N1' else '110')
  k=K.build(b,rng.randrange(1<<32),b['factor'],'W');assert not k.get('not_built'),k
  k['tape_hash']=digest([k['S'],k['read'],k['actions'],k['tapes']])
  k=K.configure(k,3,3);K.audit(k)
 k['machine']=machine;return k
def encrypt(pt,k,audit=True):
 S=[];guards=0
 for p in pt:
  c,ng,ns=K.encode(k,p);S.append(c);guards+=ng
  if audit:
   assert DEC.decode(c,k)==(p,ng,ns),'full roundtrip'
   if k['machine']=='I_ARC':assert IA.encode(p,k,False)[0]==c,'I_ARC independent committed path'
 assert not any(x==y for b in S for x,y in zip(b,b[1:]))
 return S,guards
PLANROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/k0_redteam_dose_20261102/generated/plans')
PLANPINS={}
def source(A,framing,trial,index):
 if framing=='EYE':
  rel=Path('results/k0_redteam_dose_20261102/generated/plans')/f'REAL_{index%128}.json';p=ROOT/rel
  if not p.exists():p=PLANROOT/p.name
  SB.PLAN=read(p);PLANPINS[str(p)]=sha(p)
  # Generate with the selected language and historical book rotation.
  i=2*index+int(A==30)
  for attempt in range(100):
   s=SB.generate(trial+attempt*1000000,i)
   if not s['reject_no24']:
    assert s['A']==A;return s['pt'],dict(book=s['book'],plan=str(p),attempts=attempt+1)
  raise RuntimeError('public source rejection cap')
 books=SB.books();bs=[b for b in books if b['language']==('en' if A==27 else 'fi')];b=bs[index%len(bs)];rng=random.Random(seed('free',trial,A));lookup={c:i for i,c in enumerate(b['alphabet'])};pt=[]
 for n in L:
  at=rng.randrange(len(b['text'])-n);pt.append([lookup[c]for c in b['text'][at:at+n]])
 return pt,dict(book=b['book'],mode='independent contiguous public-book windows')
def matched_null(framing,trial):
 """Uniform 83-color proper coloring of the prefix-tree forest, forks distinct."""
 rng=random.Random(seed('null',framing,trial));out=[[]for _ in L]
 for t in range(max(L)):
  active=[b for b,n in enumerate(L)if t<n];parent={b:b for b in active}
  def root(b):
   while parent[b]!=b:b=parent[b]
   return b
  if framing=='EYE':
   for i,j,f in TREE:
    if t<f:parent[root(j)]=root(i)
  groups=collections.defaultdict(list)
  for b in active:groups[root(b)].append(b)
  # At a fork, children have a common previous color; draw distinct colors
  # uniformly within each parent family. Other groups draw independently.
  colors={};blocked={g:{out[b][-1]for b in bodies if t}for g,bodies in groups.items()}
  neq=set()
  if framing=='EYE':
   for i,j,f in TREE:
    if t==f:neq.add(tuple(sorted((root(i),root(j)))))
  # Fork constraint graphs are disjoint cliques from the supplied tree.
  for g,bodies in sorted(groups.items()):
   ban=blocked[g]|{colors[h]for h in colors if tuple(sorted((g,h)))in neq}
   c=rng.choice([v for v in range(83)if v not in ban]);colors[g]=c
   for b in bodies:out[b].append(c)
 assert structural(out,83,framing,L) is None
 return out
def true_survives(S,k):
 n=83;times=5 if k['machine']=='I_ARC' else 4;loc={c:p for p,c in enumerate(k['deck'])};R=set(k['read'])
 return all((loc[c]-t)%n in R for b in S for t,c in enumerate(b[:times]))
def summary(rows):
 good=[r for r in rows if not r['zero']]
 def quant(v):
  v=sorted(v);out=[]
  for p in (.05,.5,.95):
   at=(len(v)-1)*p;j=math.floor(at);f=at-j;out.append(v[j]*(1-f)+v[min(j+1,len(v)-1)]*f)
  return out
 return dict(n=len(rows),zero=sum(r['zero']for r in rows),zero_fraction=sum(r['zero']for r in rows)/len(rows),exact=sum(r.get('exact',False)for r in rows),bits_removed_quantiles_bounds=[quant([r['bits_removed'][i]for r in good])for i in (0,1)] if good else None,label_bits_quantiles_bounds=[quant([r['label_bits_removed'][i]for r in good])for i in (0,1)] if good else None,bank_bits_quantiles=quant([r['bank_bits_removed']for r in good])if good else None,origin_bits_removed=0)
def toy_key(N,A,machine,rng):
 banks0=[tuple(i for i in range(N)if b>>i&1)for b in range(1<<N)if b.bit_count()==A and not any(b>>i&1 and b>>((i+1)%N)&1 for i in range(N))]
 read=list(rng.choice(banks0));origin=rng.randrange(A);read=read[origin:]+read[:origin];deck=rng.sample(range(N),N);actions=[]
 for a in range(A):
  for _ in range(10000):
   T=list(range(N))
   if machine=='I_ARC':
    for pool in [read,[p for p in range(N)if p not in read]]:
     x,y=rng.sample(pool,2);T[x],T[y]=T[y],T[x]
   else:
    for j in range(8):x,y=rng.sample(range(N),2);T[x],T[y]=T[y],T[x]
   U=[(p+1)%N for p in T]
   if machine=='I_ARC' or (not(set(U[p]for p in read)&set(read)) if machine=='W_N1' else not any(U[p]==read[a]for p in read)):break
  else:raise RuntimeError('toy action cap')
  actions.append(U)
 return dict(deck=deck,read=read,actions=actions,S=[(p+1)%N for p in range(N)],machine=machine)
def toy_encrypt(pt,k):
 out=[];A=len(k['read']);N=len(k['deck']);spare=next(p for p in range(N)if p not in k['read'])
 for body in pt:
  deck=k['deck'][:];c=[]
  for t,a in enumerate(body):
   shift=sum(x+1 for x in body[max(0,t-3):t]);p=k['read'][(a+shift)%A]
   if k['machine']!='I_ARC' and c and deck[p]==c[-1]:p=spare
   c.append(deck[p]);U=k['S']if t<3 else k['actions'][body[t-3]];deck=[deck[p]for p in U]
  out.append(c)
 return out
def controls():
 clock('stage1_before');setup();tiny=[]
 for machine in MACHINES:
  for A in [2,3]:
   for i in range(32):
    rng=random.Random(seed('tiny',BUILD_ROUND,machine,A,i));k=toy_key(7,A,machine,rng);pt=[[rng.randrange(A)for _ in range(8)]for _ in range(3)];S=toy_encrypt(pt,k)
    row=count(S,machine,A,'FREE',7,None);times=5 if machine=='I_ARC'else 4;req=requirements(S,times);arr=(C.c_int*len(req))(*req)
    brute=library().brute905(7,A,times,arr,len(req))
    assert row['exact'] and int(row['survivors_lower'])==brute,(machine,A,i,row,brute)
    tiny.append(dict(machine=machine,A=A,i=i,count=brute))
 # Exact bank-histogram oracle independent of gap formulas.
 hist=[]
 for N in [7,9,11]:
  for A in range(2,(N+1)//2):
   for times in [4,5]:
    brute=collections.Counter()
    for b in itertools.combinations(range(N),A):
     R=set(b)
     if any((p+1)%N in R for p in R):continue
     n=[0]*32
     for s in range(N):n[sum(1<<t for t in range(times)if (s-t)%N in R)]+=1
     brute[tuple(n)]+=1
    assert dict(banks(N,A,times))==brute,(N,A,times)
    hist.append(dict(N=N,A=A,k=times,banks=sum(brute.values())))
 clock('stage1_tiny_complete',cases=len(tiny),bank_histograms=len(hist))
 cells={};owned=[]
 for machine in MACHINES:
  for A in [27,30]:
   rows=[]
   for i in range(64):
    trial=905100000+BUILD_ROUND*1000000+MACHINES.index(machine)*100000+(A-27)*1000+i;pt,meta=source(A,'EYE',trial,i);k=make_key(machine,A,trial);S,g=encrypt(pt,k)
    assert true_survives(S,k);r=count(S,machine,A);assert not r['zero'];rows.append(r)
    owned.append(dict(kind='control',machine=machine,A=A,i=i,trial=trial,source=meta,pt=pt,key=k,S=S,row=r))
   cells[f'{machine}__{A}']=dict(survived=64,n=64,roundtrip_characters=64*sum(L),summary=summary(rows))
   clock('stage1_cell_complete',cell=f'{machine}__{A}')
 with(G/'control_packets.jsonl').open('w')as f:
  for q in owned:f.write(canon(q)+'\n')
 # Faults are run through final_label; all must reach FAILED_CONTROL.
 q=owned[0];k=q['key'];S=q['S'];pt=q['pt'];faults=[]
 bad=copy.deepcopy(k);bad['read']=[(p+1)%83 for p in bad['read']];ok=true_survives(S,bad)
 faults.append(dict(fault='wrong_site_table',caught=not ok,final=final_label(ok,[q['row']]),mechanism='true-key membership'))
 bad=copy.deepcopy(k);bad['read']=bad['read'][1:]+bad['read'][:1]
 try:ok=all(DEC.decode(c,bad)[0]==p for c,p in zip(S,pt))
 except ValueError:ok=False
 faults.append(dict(fault='origin_plus_one',caught=not ok,final=final_label(ok,[q['row']]),mechanism='known synthetic physical key binding; membership deliberately origin-invariant'))
 test=[list(range(8)),list(range(8))];test[1][5]=20;test[1][6]=21;tree=[(0,1,6)]
 baseline=count(test,'K_N1',27,'EYE',83,None,tree)
 mutant=count(test,'K_N1',27,'EYE',83,None,[])
 ok=baseline['zero'] and mutant['zero']
 faults.append(dict(fault='dropped_opening_equality',caught=not ok,final=final_label(ok,[mutant]),mechanism='one essential toy opening equation removed',baseline=baseline['structural_failure']))
 swapped=S[:];swapped[0],swapped[6]=swapped[6],swapped[0];r=count(swapped,'I_ARC',27)
 ok=not r['zero'];faults.append(dict(fault='swapped_body',caught=not ok,final=final_label(ok,[r]),mechanism=r['structural_failure']))
 assert all(x['caught']and x['final']=='FAILED_CONTROL'for x in faults)
 out=dict(passed=True,tiny=tiny,bank_histogram_oracles=hist,full_size=cells,faults=faults,repairs=[dict(stage='pre-data',bug='C++ Flow closing brace missing',resolution='fixed brace before first build succeeded; no data or numerical result'),dict(stage='pre-data',bug='unavailable python alias/Boost headers and wrong optional source path',resolution='explicit venv, signed128 core, committed marathon52/source_native878.cpp')],reseed_rounds=0)
 out['repairs'].append(dict(stage='control-build round0',bug='direct K.build adapter omitted tape_hash required by configure',resolution='construct the committed tape digest before configure; discarded incomplete cohort',unsound_numeric_result=False))
 out['repairs'].append(dict(stage='fault-grader round1',bug='expected illegal-reader exception from wrong-origin mutant was not caught',resolution='treat ValueError as failed physical binding; all controls regenerated with fresh round2 seeds',unsound_numeric_result=False))
 out['reseed_rounds']=BUILD_ROUND
 write(D/'CONTROLS.json',out);write(D/'PLAN_PINS.json',PLANPINS);clock('stage1_complete',passed=True)
def pilot():
 clock('stage2_before');setup();assert read(D/'CONTROLS.json')['passed'];cells={};nulls={};raw=[]
 for framing in ['FREE','EYE']:
  for A in [27,30]:
   for i in range(16):
    trial=905200000+int(framing=='EYE')*100000+(A-27)*1000+i;pt,meta=source(A,framing,trial,i)
    for machine in MACHINES:
     k=make_key(machine,A,trial+MACHINES.index(machine)*10000);S,g=encrypt(pt,k);assert true_survives(S,k);r=count(S,machine,A,framing);assert not r['zero']
     cells.setdefault(f'{machine}__{A}__{framing}',[]).append(r);raw.append(dict(kind='plant',framing=framing,machine=machine,A=A,i=i,trial=trial,S=S,pt=pt,key=k,row=r,source=meta))
  for i in range(64):
   S=matched_null(framing,905250000+i)
   for A in [27,30]:
    for machine in MACHINES:
     r=count(S,machine,A,framing);nulls.setdefault(f'{machine}__{A}__{framing}',[]).append(r);raw.append(dict(kind='null',framing=framing,machine=machine,A=A,i=i,S=S,row=r))
  clock('stage2_framing_complete',framing=framing)
 with(G/'pilot_packets.jsonl').open('w')as f:
  for q in raw:f.write(canon(q)+'\n')
 ps={c:summary(v)for c,v in cells.items()};ns={c:summary(v)for c,v in nulls.items()};reach={f'{m}__{a}':ns[f'{m}__{a}__EYE']['zero_fraction']>=.05 for m in MACHINES for a in [27,30]}
 write(D/'PILOT.json',dict(plants=ps,nulls=ns,exclusion_reachable=reach,rule='>=5% of64 Eye-framed nulls zero; otherwise Eye report-only',free_counts='certified integer bounds when m>10'))
 write(D/'PLAN_PINS.json',PLANPINS);clock('stage2_complete',exclusion_reachable=reach)
def main_stage():
 clock('stage3_before',pilot_reachable=read(D/'PILOT.json')['exclusion_reachable']);setup();cells={};nulls={}
 with(G/'main_packets.jsonl').open('w')as f:
  for A in [27,30]:
   for i in range(256):
    trial=905300000+(A-27)*1000+i;pt,meta=source(A,'EYE',trial,i)
    for machine in MACHINES:
     k=make_key(machine,A,trial+MACHINES.index(machine)*10000);S,g=encrypt(pt,k);assert true_survives(S,k);r=count(S,machine,A);assert not r['zero'];cells.setdefault(f'{machine}__{A}',[]).append(r)
     f.write(canon(dict(kind='plant',machine=machine,A=A,i=i,trial=trial,source=meta,pt=pt,key=k,S=S,row=r))+'\n')
    if i%32==31:clock('stage3_progress',A=A,complete=i+1)
  for i in range(256):
   S=matched_null('EYE',905350000+i)
   for A in [27,30]:
    for machine in MACHINES:
     r=count(S,machine,A);nulls.setdefault(f'{machine}__{A}',[]).append(r);f.write(canon(dict(kind='null',machine=machine,A=A,i=i,S=S,row=r))+'\n')
  labels={m:final_label(True,cells[m+'__27']+cells[m+'__30'])for m in MACHINES}
  alphabetlabels={c:final_label(True,rows)for c,rows in cells.items()}
 out=dict(plants={c:summary(v)for c,v in cells.items()},nulls={c:summary(v)for c,v in nulls.items()},machine_labels=labels,alphabet_labels=alphabetlabels,W_N1='report-only',threads=1,workers=1)
 write(D/'MAIN.json',out);write(D/'PLAN_PINS.json',PLANPINS);clock('stage3_complete',labels=labels)
def pending(tag):
 rows=[];ledger=ROOT/'notes/IDEAS.md'
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  body=p.read_text();rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
  target=G/'pending'/p.name;target.parent.mkdir(exist_ok=True);target.write_text(body)
  # Markdown source was relative to notes/pending; preserve all labels verbatim.
  body=body.replace('](../','](')
  with ledger.open('a')as f:f.write('\n\n<!-- step905 administrative fold '+p.name+' -->\n'+body+'\n')
  p.unlink()
 write(D/f'PENDING_{tag.upper()}.json',dict(rows=rows,label_changes=False))
 return rows
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='controls':controls()
 elif cmd=='pilot':pilot()
 elif cmd=='main':main_stage()
 elif cmd=='pending':pending(sys.argv[2])
 elif cmd=='clock':clock(sys.argv[2])
