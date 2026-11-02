"""Marathon55 synthetic runner. One worker; no actual-input loader."""
import os
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[name]='1'
import sys,types,json,math,time,datetime,hashlib,random,itertools,collections,ctypes as C,statistics,subprocess,resource,copy,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';START=datetime.datetime.fromisoformat('2026-11-02T13:48:49+00:00')
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',PYTHONPYCACHEPREFIX=str(G/'cache'))
def module(name,file):
 spec=importlib.util.spec_from_file_location(name,D/file);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
BASE=module('counter905','counter905_908.py');OLD=module('base905_908','base905_908.py');NEW=module('counter908','counter908.py')
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(*x):return int(hashlib.sha256(canon([908,*x]).encode()).hexdigest()[:16],16)
def usage():
 r=resource.getrusage(resource.RUSAGE_SELF);c=resource.getrusage(resource.RUSAGE_CHILDREN);return r.ru_utime+r.ru_stime+c.ru_utime+c.ru_stime
CPU_START=usage()
def clock(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();old=read(D/'CPU.json')if(D/'CPU.json').exists()else dict(cpu_seconds=0)
 cpu=old['cpu_seconds']+usage()-CPU_START
 r=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,numerical_cpu_seconds_measured=cpu,administrative_cpu_reserve=300,**kw)
 with(D/'CLOCK.jsonl').open('a')as f:f.write(canon(r)+'\n')
 write(G/'checkpoint.json',r);print(canon(r),flush=True)
 assert elapsed<12600,'awake cap';assert cpu+300<3600,'numerical CPU cap';return r
PINS={};PLANPINS={}
def setup():
 common=types.ModuleType('common908');common.__dict__.update(OLD.__dict__);common.G=G;common.D=D;common.ROOT=ROOT
 for source,target in [('results/threaded_ancestry_20261102/native879.cpp','native879.dylib'),('results/marathon52_20261102/source_native878.cpp','source878.dylib')]:
  PINS[source]=sha(ROOT/source)
  if not(G/target).exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/source),'-o',str(G/target)],check=True)
 OLD.IA=OLD.relocate('IA908','results/threaded_ancestry_20261102/codec878.py',common)
 OLD.K=OLD.relocate('K908','results/threaded_ancestry_20261102/laws879.py',common)
 OLD.DEC=OLD.relocate('DEC908','results/threaded_ancestry_20261102/decoder879.py',common)
 OLD.SB=OLD.relocate('SB908','results/threaded_ancestry_20261102/sb878.py',common)
 OLD.SB.BOOKPATH=Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json');PINS[str(OLD.SB.BOOKPATH)]=sha(OLD.SB.BOOKPATH)
 OLD.SB.plan=lambda:OLD.SB.PLAN if OLD.SB.PLAN is not None else (_ for _ in()).throw(PermissionError('synthetic saved plan required'))
 OLD.SB.seed=lambda *tags:int.from_bytes(hashlib.sha256(canon([885,*tags]).encode()).digest()[:8],'little')
 for f,target in [('count905_908.cpp','count905.dylib'),('count908.cpp','count908.dylib')]:
  if not(G/target).exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(D/f),'-o',str(G/target)],check=True)
 PINS.update(OLD.PINS);write(D/'INPUT_PINS.json',PINS)
def source(A,trial,i):
 pt,meta=OLD.source(A,'EYE',trial,i);PLANPINS.update(OLD.PLANPINS);return pt,meta
def packet(stage,machine,A,i):
 trial=908000000+{'control':100000,'pilot':200000,'main':300000}[stage]+(A-27)*1000+i
 pt,meta=source(A,trial,i);key=OLD.make_key(machine,A,trial+10000*int(machine=='K_N1'));S,g=OLD.encrypt(pt,key)
 assert OLD.true_survives(S,key)
 return dict(kind='plant',stage=stage,machine=machine,A=A,i=i,trial=trial,source=meta,key=key,pt=pt,S=S,guards=g)
def dump(f,q):f.write(canon(q)+'\n');f.flush()
def scan(path):
 with Path(path).open()as f:
  for line in f:yield json.loads(line)
def variants():return [(c,[c])for c in NEW.CONSTRAINTS]+[('ALL',NEW.CONSTRAINTS)]
def toy_brute(N,A,req,H=100,late=None):
 m=len(req);pos=(C.c_int*m)(*(p for p,n in req));neg=(C.c_int*m)(*(n for p,n in req));ts=(C.c_uint64*m)(*(late or[0]*m))
 return int(NEW.lib().toy908(N,A,pos,neg,m,H,ts))
def faults_for(c,toys,control_packets):
 out=[]
 if c=='C1':
  for fault,req,mut in [('omitted_negative',[(1,0),(0,16)],[(1,0),(0,0)]),('negative_becomes_positive',[(1,0),(0,16)],[(1,0),(16,0)])]:
   expected=toy_brute(7,2,req);wrong=NEW.signed_count(7,2,tuple(sorted(mut)));ok=expected==wrong
   out.append(dict(fault=fault,expected=expected,mutant=wrong,caught=not ok,final=NEW.final_label(ok,[],0)if not ok else'NOT_CAUGHT'))
 elif c in ['C2','C3']:
  req=[(1,0),(2,0),(0,0)];times=[0,0,2 if c=='C2'else 6];h=3
  actual=toy_brute(7,2,req,h,times);base=toy_brute(7,2,req);assert actual<base
  # One mutant silently drops the membership; one supplies an unsound exact lower.
  for fault,wrong in [('dropped_late_membership',base),('invalid_lower_bound_equals_base',base)]:
   ok=wrong<=actual if fault.startswith('invalid')else wrong==actual
   out.append(dict(fault=fault,expected=actual,mutant=wrong,caught=not ok,final=NEW.final_label(ok,[],0)if not ok else'NOT_CAUGHT'))
 else:
  S=[[0,1,2,4,5,6,7,8],[0,1,3,2,9,10,11,12]];tree=[(0,1,2)];truth=NEW.cross_fork_failure(S,tree)is None
  wrong=NEW.cross_fork_failure(S,[])is None;ok=truth==wrong
  out.append(dict(fault='dropped_fork_slab',caught=not ok,final=NEW.final_label(ok,[],0)if not ok else'NOT_CAUGHT'))
  q=control_packets[0];S=q['S'];truth=NEW.cross_fork_failure(S)is None;wrong=not any(S[i][0]==S[j][0]for i,j,f in BASE.TREE);ok=truth==wrong
  out.append(dict(fault='cross_clock_changed_to_same_clock',caught=not ok,final=NEW.final_label(ok,[],0)if not ok else'NOT_CAUGHT'))
 assert all(x['caught']and x['final']=='FAILED_CONTROL'for x in out),(c,out)
 return out
def controls():
 clock('stage2_before');setup();toys=[]
 # Exhaust all 3^5 signed masks for one observed face, against full N! oracle.
 for digits in itertools.product([0,1,2],repeat=5):
  p=sum(1<<t for t,x in enumerate(digits)if x==1);n=sum(1<<t for t,x in enumerate(digits)if x==2);req=((p,n),)
  got=NEW.signed_count(7,2,req);exact=toy_brute(7,2,req);assert got==exact,(req,got,exact)
  toys.append(dict(kind='signed',N=7,A=2,req=req,count=str(exact)))
 for N,A in [(7,2),(9,3)]:
  for i,req in enumerate([[(1,0),(2,0),(4,0),(0,16)],[(1,0),(2,0),(0,16)],[(1,16),(2,0)],[(16,16)],[(1,0),(4,0),(16,0)],[(5,0),(2,0),(0,16)]]):
   exact=toy_brute(N,A,req);got=NEW.signed_count(N,A,tuple(sorted(req)));assert exact==got
   toys.append(dict(kind='signed-multiface',N=N,A=A,req=req,count=str(exact)))
  for h in range(N-2,N):
   req=[(1,0),(2,0),(0,0),(0,0)];base=toy_brute(N,A,req)
   for t in [1,2]:
    for name,late in [('C2',[0,0,1<<t,0]),('C3',[0,0,(1<<t)|(1<<min(t+1,N-1)),0]),('C2+C3',[0,0,1<<t,1<<t])]:
     exact=toy_brute(N,A,req,h,late);hs=[max(0,N-h-min(j for j in range(N)if mask>>j&1))for mask in late if mask];lo,hi=NEW.bounds(base,N,2,hs)
     # base counts use four named labels; two unconstrained names are uniform unused sites after fixing first2.
     assert lo<=exact<=hi,(N,A,h,t,name,lo,exact,hi)
     toys.append(dict(kind='late-bounds',constraint=name,N=N,A=A,H=h,t=t,base=str(base),lower=str(lo),count=str(exact),upper=str(hi)))
 checked=C.c_uint64();NEW.lib().cross908.argtypes=[C.c_void_p];NEW.lib().cross908.restype=C.c_uint64
 failed=int(NEW.lib().cross908(C.byref(checked)));assert failed==0
 clock('stage2_toys_complete',toy_cases=len(toys),cross_fork_pairs=checked.value)
 cells={};packets=[];positive={};rows={}
 with(G/'controls.jsonl').open('w')as f:
  for machine in ['I_ARC','K_N1']:
   for A in [27,30]:
    cell=f'{machine}__{A}';ret=collections.Counter();pc=[]
    for i in range(64):
     q=packet('control',machine,A,i);q['base']=BASE.count(q['S'],machine,A);q['rows']={}
     if A==27 and i<32:pc.append(q['base']['bits_removed'][0])
     for c,which in variants():
      r=NEW.count(q['S'],machine,A,which);ok=NEW.true_retained(q['S'],q['key'],which);assert ok and not r['zero'],(cell,i,c,r)
      r['true_retained']=ok;q['rows'][c]=r;ret[c]+=int(ok);rows.setdefault((cell,c),[]).append(r)
     packets.append(q);dump(f,q)
    cells[cell]=dict(n=64,retained=dict(ret),roundtrip_characters=64*sum(BASE.L))
    if A==27:
     target=12.927812 if machine=='I_ARC'else 9.694844;median=statistics.median(pc);positive[machine]=dict(n=32,unchanged_counter=True,median=median,target=target,absolute_difference=abs(median-target),passed=abs(median-target)<=1)
     assert positive[machine]['passed']
    clock('stage2_cell_complete',cell=cell,retained=64)
 faults={c:faults_for(c,toys,packets)for c in NEW.CONSTRAINTS}
 result=dict(passed=True,positive_control=positive,toys=toys,cross_fork_exhaustive=dict(N=5,A=2,length=7,all_independent_banks=True,all_origins=True,all_region_preserving_rows=True,all_ordered_distinct_first_fork_0_1_2_word_pairs=True,pairs=checked.value,failures=failed,relabel_covariance='Equalities are invariant under all5! face renamings; canonical deck suffices.'),full_size=cells,faults=faults,repairs=[],construction_round=0)
 write(D/'CONTROLS.json',result);write(D/'PLAN_PINS.json',PLANPINS);clock('stage2_complete',passed=True)
def matched_null(i,stage):
 p=read('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/k0_redteam_dose_20261102/generated/plans/REAL_0.json');ids=p['ids'];n=len(p['groups']);edges=set(tuple(sorted(x))for x in p['neq'])
 for off,length in zip(OLD.OFF,BASE.L):
  for t in range(length-1):edges.add(tuple(sorted((ids[off+t],ids[off+t+1]))))
 assert all(a!=b for a,b in edges)
 adj=[set()for _ in range(n)]
 for a,b in edges:adj[a].add(b);adj[b].add(a)
 rng=random.Random(seed('null',stage,i));order=list(range(n));rng.shuffle(order);colors={}
 for a in order:
  ban={colors[b]for b in adj[a]if b in colors};avail=[c for c in range(83)if c not in ban];assert avail
  colors[a]=rng.choice(avail)
 flat=[colors[c]for c in ids];S=[flat[o:o+l]for o,l in zip(OLD.OFF,BASE.L)];assert BASE.structural(S,83,'EYE',BASE.L)is None
 for h in read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']:
  assert S[h['i']][h['start']:h['end']]==S[h['j']][h['other_start']:h['other_end']]
 return S
def pilot():
 clock('stage3_before');assert read(D/'CONTROLS.json')['passed'];setup();rows={};nullrows={}
 with(G/'pilot.jsonl').open('w')as f:
  for machine in ['I_ARC','K_N1']:
   for A in [27,30]:
    cell=f'{machine}__{A}'
    for i in range(32):
     q=packet('pilot',machine,A,i);q['rows']={}
     for c,which in variants():
      r=NEW.count(q['S'],machine,A,which);r['true_retained']=NEW.true_retained(q['S'],q['key'],which);assert r['true_retained']and not r['zero']
      q['rows'][c]=r;rows.setdefault((cell,c),[]).append(r)
     dump(f,q)
    clock('stage3_cell_complete',cell=cell)
  for i in range(64):
   S=matched_null(i,'pilot');q=dict(kind='null',stage='pilot',i=i,S=S,rows={})
   for machine in ['I_ARC','K_N1']:
    for A in [27,30]:
     cell=f'{machine}__{A}';q['rows'][cell]={}
     for c,which in variants():
      r=NEW.count(S,machine,A,which);q['rows'][cell][c]=r;nullrows.setdefault((cell,c),[]).append(r)
   dump(f,q)
 cells={cell:{c:NEW.summary(v)for(key,c),v in rows.items()if key==cell}for cell in ['I_ARC__27','I_ARC__30','K_N1__27','K_N1__30']}
 ns={cell:{c:NEW.summary(v)for(key,c),v in nullrows.items()if key==cell}for cell in cells}
 continuing=[];stops={}
 for c in NEW.CONSTRAINTS:
  allsmall=all(cells[cell][c]['median_increment_bits'][1]<=1 for cell in cells)
  strong=any(cells[cell][c]['median_increment_bits'][0]>1 for cell in cells)
  if allsmall:stops[c]='STOP_UPPER_MEDIAN_AT_MOST_1_BOTH_MACHINES'
  elif strong:continuing.append(c)
  else:stops[c]='INCOMPLETE_INTERVAL_STRADDLES_1'
 continuing=continuing[:3]
 out=dict(plants=cells,nulls=ns,continuing_constraints=continuing,stops=stops,main_variants=[continuing]if continuing else[],power_rule='pilot zero fraction>=.05 per machine/alphabet',exclusion_reachable={cell:{c:ns[cell][c]['zero_fraction']>=.05 for c in ns[cell]}for cell in cells},main_rule='only individually continuing constraints in conjunction',null_conditioning='REAL537 quotient proper-coloring;18 literal map spans are isomorphisms with identity chart; paired packets across cells')
 write(D/'PILOT.json',out);write(D/'NULLS.json',dict(pilot=ns,main=None,sampler='seed908, random vertex order, uniformly chosen allowed color at each vertex; nonuniform graph coloring',matched_features=['opening equalities and fork inequalities','body lengths','no doubles','18 map spans at saved lengths and nonzero offsets'],extra_conditioning='complete REAL537 quotient literal equality ties',draws_independent=True,cells_paired=True))
 write(D/'PLAN_PINS.json',PLANPINS);clock('stage3_complete',continuing=continuing,stops=stops)
def main_stage():
 p=read(D/'PILOT.json');which=p['continuing_constraints'];clock('stage4_before',constraints=which)
 if not which:
  write(D/'MAIN.json',dict(status='NOT_RUN_RULE_STOP',reason='All admitted constraints have certified pilot median upper increment<=1 on both machines, or an unresolved interval.',plants={},step_label='NOTHING_PAYS'));clock('stage4_complete',status='NOT_RUN_RULE_STOP');return
 setup();rows={};nullrows={}
 with(G/'main.jsonl').open('w')as f:
  for machine in ['I_ARC','K_N1']:
   for A in [27,30]:
    cell=f'{machine}__{A}'
    for i in range(256):
     q=packet('main',machine,A,i);r=NEW.count(q['S'],machine,A,which);r['true_retained']=NEW.true_retained(q['S'],q['key'],which);assert r['true_retained']and not r['zero'];q['row']=r;dump(f,q);rows.setdefault(cell,[]).append(r)
     if i%32==31:clock('stage4_progress',cell=cell,complete=i+1)
  for i in range(256):
   S=matched_null(i,'main');q=dict(kind='null',stage='main',i=i,S=S,rows={})
   for machine in ['I_ARC','K_N1']:
    for A in [27,30]:
     cell=f'{machine}__{A}';r=NEW.count(S,machine,A,which);q['rows'][cell]=r;nullrows.setdefault(cell,[]).append(r)
   dump(f,q)
 labels={cell:NEW.final_label(True,v)for cell,v in rows.items()};step='CONSTRAINT_PAYS'if'CONSTRAINT_PAYS'in labels.values()else'CONSTRAINT_WEAK'if'CONSTRAINT_WEAK'in labels.values()else'NOTHING_PAYS'
 result=dict(status='COMPLETE',constraints=which,plants={cell:NEW.summary(v)for cell,v in rows.items()},nulls={cell:NEW.summary(v)for cell,v in nullrows.items()},true_keys={cell:dict(retained=sum(r['true_retained']for r in v),n=len(v))for cell,v in rows.items()},labels=labels,step_label=step,exclusion_reachable={cell:all(p['exclusion_reachable'][cell][c]for c in which)for cell in rows})
 write(D/'MAIN.json',result);n=read(D/'NULLS.json');n['main']=result['nulls'];write(D/'NULLS.json',n);write(D/'PLAN_PINS.json',PLANPINS);clock('stage4_complete',labels=labels,step_label=step)
 # Stage5 cannot read any Eye bytes unless a frozen pre-read commit exists.
 clock('stage5_before',main_label=step)
 if step!='CONSTRAINT_PAYS':write(D/'EYE_STATUS.json',dict(status='NOT_RUN_RULE_STOP',reason='Stage4 does not read CONSTRAINT_PAYS',Eye_reads=0,Eye_hashes=0,decoded_characters=0));clock('stage5_complete',status='NOT_RUN_RULE_STOP',eye_reads=0)
 else:write(D/'EYE_STATUS.json',dict(status='FREEZE_AND_COMMIT_REQUIRED',Eye_reads=0,reason='Counter must be frozen and committed before one optional actual count.'))
def finish_cpu(cmd,status):
 p=D/'CPU.json';old=read(p)if p.exists()else dict(cpu_seconds=0,worker_wall_seconds=0,runs=[])
 cpu=usage()-CPU_START;wall=time.monotonic()-WALL_START;old['cpu_seconds']+=cpu;old['worker_wall_seconds']+=wall;old['runs'].append(dict(command=cmd,status=status,cpu_seconds=cpu,worker_wall_seconds=wall,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));old['conservative_machine_seconds']=max(old['cpu_seconds'],old['worker_wall_seconds'])+300;write(p,old)
if __name__=='__main__':
 cmd=sys.argv[1];WALL_START=time.monotonic();status='PASS'
 try:
  if cmd=='controls':controls()
  elif cmd=='pilot':pilot()
  elif cmd=='main':main_stage()
  elif cmd=='clock':clock(sys.argv[2])
  else:raise ValueError(cmd)
 except BaseException as e:
  status=type(e).__name__+': '+str(e)
  p=D/'FAILURES.json';r=read(p)if p.exists()else[];r.append(dict(command=cmd,error=status,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));write(p,r);raise
 finally:finish_cpu(cmd,status)
