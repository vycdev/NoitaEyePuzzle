"""ANNEALSEED/1384: saved synthetic W4 puzzles only, one timed child at a time.

Actions: stage0, stage1, stage2, stage3, close. Run with the venv Python and -B.
The allowlist excludes inherited order-5 S tables and evaluator source. Thus
this run cannot grade their frozen selection rule or produce a gate handoff.
No replacement S table or acceptance threshold is fitted.
"""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
 os.environ[k]='1'
import collections,ctypes,datetime as dt,hashlib,itertools,json,math,random,resource,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/as1384';R=ROOT/'results/annealseed_1384_20261117'
HL=ROOT/'generated/hl1334';HW=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/hw1321');EM=Path('/Users/vycdev/code/NoitaEyePuzzle/generated/em1379')
PY='/Users/vycdev/eyeloop/venv/bin/python';ABC='abcdefghijklmnopqrstuvwxyz ';START=json.loads((R/'START.json').read_text())
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09,0)
libproc=ctypes.CDLL('/usr/lib/libproc.dylib')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,z):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(z,indent=2,ensure_ascii=False,allow_nan=False)+'\n');tmp.replace(p)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(name,**z):
 with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**z))+'\n')
def clock(stage):
 elapsed=time.monotonic()-START['start_awake'];free=shutil.disk_usage(ROOT).free
 event('CLOCK',stage=stage,awake_seconds=elapsed,free_bytes=free)
 assert elapsed<12600,'TASK_TIME_LIMIT';assert free>=6*1024**3,'DISK_FLOOR';return elapsed
def checkpoint(name,**z):
 z.update(utc=utc(),awake_seconds=clock(name));write(R/(name+'.json'),z);print(name,json.dumps(z,ensure_ascii=False)[:1800],flush=True)
def rss(pid):
 buf=ctypes.create_string_buffer(4096)
 if libproc.proc_pid_rusage(pid,2,ctypes.byref(buf))!=0:return 0
 return ctypes.c_uint64.from_buffer(buf,64).value
def limits():
 # Darwin rejects a finite RLIMIT_RSS here despite reporting an unlimited
 # inherited value. Enforce the requested bound with proc_pid_rusage instead.
 pass
def timed(args,tag,cap):
 elapsed=clock('before_'+tag);assert elapsed+cap+20<12600,'INSUFFICIENT_TASK_TIME'
 log=G/'tmp'/(tag+'.log');assert not log.exists(),('refuse overwrite',tag)
 beg=time.monotonic();peak=0;reason=None
 with log.open('w') as f:
  p=subprocess.Popen(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT,preexec_fn=limits)
  event('CHILDREN',event='launch',tag=tag,pid=p.pid,args=list(map(str,args)),timeout_seconds=cap)
  try:
   last=beg
   while p.poll() is None:
    age=time.monotonic()-beg;peak=max(peak,rss(p.pid))
    if age>cap:reason='TIME_LIMIT';p.kill();break
    if peak>3*1024**3:reason='RSS_LIMIT';p.kill();break
    if time.monotonic()-last>=30:
     print('PROGRESS',tag,round(age,1),'seconds',round(peak/1024**2,1),'MiB',flush=True);last=time.monotonic()
    time.sleep(.5)
  finally:
   if p.poll() is None:p.kill()
   p.wait()
  event('CHILDREN',event='reap',tag=tag,pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-beg,peak_rss_bytes=peak,guard=reason)
 assert p.returncode==0,(tag,reason,log.read_text()[-3000:])
 return dict(seconds=time.monotonic()-beg,peak_rss_bytes=peak)
def readers(n,a):return [n*x//a for x in range(a)]
def legal(k,n,a):
 if sorted(k['q'])!=list(range(n)) or len(k['T'])!=a:return False
 rs=readers(n,a)
 for x,row in enumerate(k['T']):
  if sorted(row)!=list(range(n)) or sum(i!=v for i,v in enumerate(row))>4:return False
  if x==0 and row!=list(range(n)):return False
  if any((row[r]+1)%n==rs[x] for r in rs):return False
 return True
def encrypt(text,k,n,a):
 out=[];rs=readers(n,a)
 for body in text:
  deck=k['q'][:];row=[]
  for x in body:
   row.append(deck[rs[x]]);deck=[deck[(r+1)%n] for r in k['T'][x]]
  out.append(row)
 return out
def decode(cipher,k,n,a):
 rs=readers(n,a);lookup={r:x for x,r in enumerate(rs)};out=[]
 for row in cipher:
  deck=k['q'][:];body=[]
  for g in row:
   x=lookup.get(deck.index(g))
   if x is None:return None
   body.append(x);deck=[deck[(r+1)%n] for r in k['T'][x]]
  out.append(body)
 return out
def certificate(p,k,text):
 n,a=p['n'],p['a']
 return legal(k,n,a) and encrypt(text,k,n,a)==p['ciphertext'] and decode(p['ciphertext'],k,n,a)==text and all(c is None or c==x for row,crib in zip(text,p['crib']) for x,c in zip(row,crib))
def packet(la):return read(G/'inputs'/({'en':'w4_en0_p50','fi':'w4_fi0_p50','null':'null_p50','toy':'toy'}[la]+'.json'))
def answer(la):return read(HL/'answers'/(la+'.json'))
def frequency(p):
 c=collections.Counter(x for row in p['crib'] for x in row if x is not None)
 return sorted(range(1,p['a']),key=lambda x:(-c[x],x)),c
def serialize(p,tag,cap,key=None,reference=None):
 # Reuse the exact saved prefix-trajectory graph; only header, key and local
 # LM paths change. Graph identity is checked against each practice packet.
 la=p['language'];n,a=p['n'],p['a']
 ref=Path(reference) if reference else EM/'inputs'/('toy_W4_emit_dfs.txt' if n==7 else ('s2_null_p50.txt' if tag.startswith('null') or p==packet('null') else 's2_w4_'+la+'0_p50.txt'))
 lines=ref.read_text().splitlines();head=lines[0].split();head[3]=str(cap);lines[0]=' '.join(head)
 if key is None:key=dict(q=[-1]*n,T=[list(range(n)) if x==0 else [-1]*n for x in range(a)])
 lines[1]=' '.join(map(str,key['q']))
 for x in range(a):lines[2+x]=' '.join(map(str,key['T'][x]))
 # Keep the saved graph/observations/messages byte for byte; strip the final
 # best-first S specification, which is outside this task's input allowlist.
 end=next(j for j in range(2+a,len(lines)) if '/lm_' in lines[j])
 lines=lines[:end]+[str(G/f'lm_{la}.bin'),'0']
 path=G/'inputs'/(tag+'.txt');path.write_text('\n'.join(lines)+'\n');return path
def run_refill(la,tag,cap,key=None,votes=None,original=False,branch='emit',reference=None):
 p=packet(la);op=G/'outputs'/(tag+'.json')
 if op.exists() and (R/('SEAL_'+tag+'.json')).exists():return dict(reused_successful_sealed_call=True)
 ip=serialize(p,tag,cap,key,reference);assert not op.exists()
 args=[G/('refill' if original else 'refill_votes'),ip,op,'dfs','W4',branch,'0']
 if votes:args.append(votes)
 meta=timed(args,tag,cap+8);checkpoint('SEAL_'+tag,input=pin(ip),output=pin(op),stream=pin(str(op)+'.texts.jsonl') if Path(str(op)+'.texts.jsonl').exists() else None)
 return meta
def parse_native(path):
 v=Path(path).read_text().split();assert v[:2]==['TQ1283','1'];n,a,m=map(int,v[2:5]);met=list(map(float,v[5:14]));j=14
 q=list(map(int,v[j:j+n]));j+=n;T=[]
 for x in range(a):T.append(list(map(int,v[j:j+n])));j+=n
 text=[]
 for b in range(m):
  z=int(v[j]);j+=1;text.append(list(map(int,v[j:j+z])));j+=z
 assert j==len(v)
 return dict(key=dict(q=q,T=T),plaintext=text,seconds=met[0],cpu_seconds=met[1],proposals=int(met[2]),accepts=int(met[3]),restarts=int(met[4]),objective=met[5],lm=met[6],reader_hits=int(met[7]),crib_hits=int(met[8]))
def native_input(p,path):
 n,a=p['n'],p['a'];v=[n,a,len(p['ciphertext'])]+readers(n,a)
 for row,crib in zip(p['ciphertext'],p['crib']):v += [len(row)]+row+[x if x is not None else -1 for x in crib]
 Path(path).write_text(' '.join(map(str,v))+'\n')
def stream(tag):
 path=G/'outputs'/(tag+'.json.texts.jsonl')
 return (json.loads(line) for line in path.open()) if path.exists() else iter(())
def textset(tag):return {tuple(map(tuple,z['witness']['plaintext'])) for z in stream(tag)}
def brute():
 p=packet('toy');given=read(G/'toy_given.json');rs=readers(7,4);rows=[]
 for row in itertools.permutations(range(7)):
  if sum(i!=v for i,v in enumerate(row))<=4 and not any((row[r]+1)%7==rs[1] for r in rs):rows.append(row)
 found=set();tested=0
 for row in rows:
  T=[list(row) if x==1 else r for x,r in enumerate(given['T'])]
  for q in itertools.permutations(range(7)):
   tested+=1;good=True;k=dict(q=list(q),T=T)
   for cipher,crib in zip(p['ciphertext'],p['crib']):
    deck=list(q)
    for g,x in zip(cipher,crib):
     if x is None:break
     if deck[rs[x]]!=g:good=False;break
     deck=[deck[(r+1)%7] for r in T[x]]
    if not good:break
   if good:
    text=decode(p['ciphertext'],k,7,4)
    if text is not None:found.add(tuple(map(tuple,text)))
 expected={tuple(map(tuple,t)) for t in read(G/'toy_brute_W4.json')};assert found==expected
 write(G/'toy_brute_replay.json',dict(tested=tested,texts=[list(map(list,t)) for t in sorted(found)]))
def stage0():
 beg=clock('stage0_start');assert beg<1800
 checkpoint('METHOD',status='FROZEN',inherited_source=pin(G/'em1379_refill.cpp'),original_binary=pin(G/'refill'),vote_binary=pin(G/'refill_votes'),annealer=pin(G/'anneal'),blocked_inputs=['Inherited order-5 S files referenced by em1379 inputs are outside the explicit read allowlist.','Inherited tt1298 evaluator/smoother source also outside allowlist.'],resolution='Complete DFS and independent physical checking remain possible. Frozen S ranking,1360 selection verdict,and a fresh handoff are unavailable; no substitute S is fitted.',vote_definition='Final saved1334 endpoint and one original1321 endpoint per trajectory when present, plus3 new600s native restarts. Counts descending,ties first occurrence. Saved correlated snapshots graded but not extra votes.',restart_definition='Unchanged copied1321 native W4 annealer and saved rounded smoother warm start. Cached initializer reused;600native seconds per new seed (extra search relative to600inclusive historical endpoint). Null uses unchanged native default initializer; reported separately.',seeds=dict(en=[1384101,1384102,1384103],fi=[1384201,1384202,1384203],null=[1384301]),V='Complete whole-row DFS: nonidentity letters by descending supplied-prefix frequency,ties ID; votes first,then full inherited legal catalogue order. Names never supplied. No beam pruning.',H='Saved original1379 emit DFS;top-voted rows of k=1,2,4,6 nonidentity letters by supplied frequency. No S-based best-first is possible under allowlist.',accept_rule1360=dict(unknown_order4_floor=-2.46,S_top_two_abstain_margin=.00533242768,source='1379 saved runner and report;S unavailable'),caps=dict(oracle=300,restart=600,V=900,H=300,stage3=600))
 # Check packet identity with1334. No fresh packet is opened.
 for la in ('en','fi'):
  p=packet(la);old=read(HL/'inputs'/(la+'.json'));assert p==old
  ans=answer(la);assert certificate(p,ans['key'],ans['plaintext'])
  k=ans['key'];native_input(dict(p,crib=ans['plaintext']),G/'inputs'/('known_'+la+'.in'))
  warm=G/'inputs'/('known_'+la+'.warm');warm.write_text(' '.join(map(str,k['q']+sum(k['T'],[])))+'\n')
  op=G/'outputs'/('known_'+la+'.native')
  if not op.exists():timed([G/'anneal',G/'inputs'/('known_'+la+'.in'),G/f'lm_{la}.bin',op,0,1384000,warm],'known_'+la,15)
  z=parse_native(op);assert z['key']==k and z['plaintext']==ans['plaintext']
 # Original saved1379 toy text set, then an independent brute-force replay.
 given=read(G/'toy_given.json');run_refill('toy','toy_original',120,given,original=True)
 if not (G/'toy_brute_replay.json').exists():timed([PY,'-B',__file__,'brute'],'toy_brute',120)
 expected={tuple(map(tuple,t)) for t in read(G/'toy_brute_W4.json')};assert textset('toy_original')==expected
 # New child order is checked both without votes and with a wrong row first.
 witnesses=list(stream('toy_original'));rows=[]
 for z in reversed(witnesses):
  row=z['witness']['T'][1]
  if row not in rows:rows.append(row)
 vp=G/'inputs/toy_vote_pool.txt';vp.write_text('4 7\n0\n'+str(len(rows))+'\n'+'\n'.join(' '.join(map(str,row)) for row in rows)+'\n0\n0\n')
 vp0=G/'inputs/toy_blank_votes.txt';vp0.write_text('4 7\n0\n0\n0\n0\n')
 for tag,votes in [('toy_no_votes',vp0),('toy_vote_order_r1',vp)]:
  run_refill('toy',tag,120,given,votes=votes,branch='mrv');assert textset(tag)==expected
  assert read(G/'outputs'/(tag+'.json'))['status']=='ALL'
  for item in stream(tag):assert certificate(packet('toy'),dict(q=item['witness']['q'],T=item['witness']['T']),item['witness']['plaintext'])
 # Compare every valid leaf LM/objective to the saved original; only physical
 # valid leaves are used by the new complete row-order path.
 saved={tuple(map(tuple,z['witness']['plaintext'])):z['witness'] for z in witnesses}
 for item in stream('toy_vote_order_r1'):
  w=item['witness'];ref=saved[tuple(map(tuple,w['plaintext']))]
  assert abs(w['lm']-ref['lm'])<1e-10 and abs(w['objective']-ref['objective'])<1e-10
 checkpoint('STAGE0_REQUIRED',status='PASS',saved1379_reproduction='All5toy texts',known_key_roundtrips=2054,independent_toy=read(G/'toy_brute_replay.json')['tested'],toy_sets=dict(brute=5,original=5,new_unmodified_catalogue=5,vote_ordered=5),leaf_adapter_valid_LM_and_objective_match=True)
 # Report-only true frequent rows from1379, fixed in its inherited graph.
 for la in ('en','fi'):
  ans=answer(la);letters=[26,4,19,13] if la=='en' else [26,8,11,18]
  key=dict(q=[-1]*29,T=[row if x in letters or x==0 else [-1]*29 for x,row in enumerate(ans['key']['T'])])
  run_refill(la,'oracle_'+la,300,key,original=True);grade('oracle_'+la,la)
 checkpoint('STAGE0',status='PASS',seconds=clock('stage0_end')-beg,required_checks_pass=True,oracle='True4frequent rows plus identity,original complete emit DFS,report only;S table unavailable')
 assert clock('stage0_cap')-beg<1800
def saved_outputs(la):
 entries=[]
 for sec in (600,1200,2400):entries.append((f'1334_{sec}',parse_native(HL/'outputs'/(la+f'.at{sec}.native')),False))
 entries.append(('1334_4800',read(HL/'outputs'/(la+'.json')),True))
 old=HW/'outputs'/('p50_w4_'+la+'0.json')
 if old.exists():entries.append(('1321_1200',read(old),True))
 return entries
def row_grade(la,tag,z):
 p=packet(la);ans=answer(la);order,freq=frequency(p);allorder=sorted(range(27),key=lambda x:(-freq[x],x));k=z['key']
 exact={x:k['T'][x]==ans['key']['T'][x] for x in range(27)}
 return dict(tag=tag,language=la,top4_exact=sum(exact[x] for x in order[:4]),top8_exact=sum(exact[x] for x in order[:8]),rows_exact=sum(exact.values()),identity_exact=exact[0],names_exact=sum(x==y for x,y in zip(k['q'],ans['key']['q'])),correct=sum(x==y for row,truth in zip(z['plaintext'],ans['plaintext']) for x,y in zip(row,truth)),certificate=certificate(p,k,z['plaintext']),rows=[dict(letter=ABC[x] if x<26 else 'SPACE',id=x,supplied_frequency=freq[x],supplied_rank=allorder.index(x)+1,nonidentity_rank=order.index(x)+1 if x else None,exact=exact[x]) for x in allorder])
def stage1():
 assert read(R/'STAGE0.json')['status']=='PASS';beg=clock('stage1_start');saved=[]
 for la in ('en','fi'):
  for tag,z,use in saved_outputs(la):saved.append(dict(vote_pool=use,**row_grade(la,tag,z)))
 checkpoint('SAVED_ROWS',rows=saved,top_k_definition='Nonidentity rows by supplied-prefix frequency,ties ID;identity reported separately')
 for la,seeds in [('en',[1384101,1384102,1384103]),('fi',[1384201,1384202,1384203]),('null',[1384301])]:
  for seed in seeds:
   tag=f'anneal_{la}_{seed}';ip=G/'inputs'/(la+'.in')
   if (G/'outputs'/(tag+'.json')).exists():continue
   if la=='null':native_input(packet(la),ip)
   op=G/'outputs'/(tag+'.native');args=[G/'anneal',ip,G/f'lm_{"en" if la=="null" else la}.bin',op,600,seed]
   if la!='null':args.append(G/'inputs'/(la+'.warm'))
   else:
    if not (G/'inputs/null.warm').exists():timed([PY,'-B',__file__,'null_warm'],'null_warm',60)
    args.append(G/'inputs/null.warm')
   meta=timed(args,tag,608);z=parse_native(op);write(G/'outputs'/(tag+'.json'),z)
   assert legal(z['key'],29,27)
   checkpoint('ANNEAL_'+la+'_'+str(seed),output=pin(op),**meta,grade=row_grade(la,tag,z) if la!='null' else dict(reader_hits=z['reader_hits'],crib_hits=z['crib_hits'],certificate=certificate(packet(la),z['key'],z['plaintext'])))
 build_votes()
 starts=[json.loads(line)['awake_seconds'] for line in (R/'CLOCK.jsonl').open() if json.loads(line)['stage']=='stage1_start'];cumulative=clock('stage1_end')-min(starts)
 checkpoint('STAGE1',status='COMPLETE',seconds=cumulative,resume_seconds=clock('stage1_end')-beg,expectation='No language-selected98% claim is available without frozenS. Complete row-first search may quickly refute bad frequent rows but is expected to cap before unknown names and all remaining rows resolve.')
 assert cumulative<4500
def null_warm():
 # Uniform catalogue row proposals, rejected only for this frozen model's
 # reader legality. The initializer is independent of every plant endpoint.
 rng=random.Random(1384399);n,a=29,27;rs=readers(n,a);key=dict(q=list(range(n)),T=[list(range(n))]);rng.shuffle(key['q'])
 der={k:[p for p in itertools.permutations(range(k)) if all(i!=x for i,x in enumerate(p))] for k in (2,3,4)}
 counts=[1,406,7308,213759];sizes=[0,2,3,4]
 for x in range(1,a):
  for trial in range(100000):
   z=rng.randrange(sum(counts));k=0
   for size,count in zip(sizes,counts):
    if z<count:k=size;break
    z-=count
   row=list(range(n))
   if k:
    sites=sorted(rng.sample(range(n),k));images=rng.choice(der[k])
    for j,r in enumerate(sites):row[r]=sites[images[j]]
   if not any((row[r]+1)%n==rs[x] for r in rs):key['T'].append(row);break
  else:raise RuntimeError('null initializer rejection cap')
 assert legal(key,n,a)
 (G/'inputs/null.warm').write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
 checkpoint('NULL_INITIALIZER',seed=1384399,legal=True,warm=pin(G/'inputs/null.warm'),method='Independent uniform legalW4 rows and uniform initial names;no plant endpoint used',scope='Replacement for unsupported no-warm invocation;not the unavailable1321smoother')
def build_votes():
 summary={}
 for la,seeds in [('en',[1384101,1384102,1384103]),('fi',[1384201,1384202,1384203]),('null',[1384301])]:
  pool=[]
  if la!='null':pool=[(tag,z) for tag,z,use in saved_outputs(la) if use]
  pool += [(f'new_{seed}',read(G/'outputs'/f'anneal_{la}_{seed}.json')) for seed in seeds]
  allvotes=[];rows=[];p=packet(la);order,freq=frequency(p)
  for x in range(27):
   counts=collections.Counter(tuple(z['key']['T'][x]) for _,z in pool)
   insertion={row:i for i,row in enumerate(counts)};votes=sorted(counts,key=lambda row:(-counts[row],insertion[row]));allvotes.append([list(row) for row in votes])
   truth=tuple(answer(la)['key']['T'][x]) if la!='null' else None
   rows.append(dict(id=x,letter='SPACE' if x==26 else ABC[x],supplied_frequency=freq[x],nonidentity_rank=order.index(x)+1 if x else None,true_row_vote_rank=votes.index(truth)+1 if truth in votes else None,top_exact=votes[0]==truth if truth else None,votes=[dict(row=list(row),count=counts[row],sources=[tag for tag,z in pool if tuple(z['key']['T'][x])==row]) for row in votes]))
  path=G/'inputs'/(la+'_votes.txt');lines=['27 29']
  for votes in allvotes:lines += [str(len(votes))]+[' '.join(map(str,row)) for row in votes]
  path.write_text('\n'.join(lines)+'\n');write(G/'outputs'/(la+'_votes.json'),allvotes)
  summary[la]=dict(sources=[tag for tag,_ in pool],letters_in_branch_order=order,rows=sorted(rows,key=lambda z: (z['id']==0,z['nonidentity_rank'] or 0)),vote_file=pin(path))
 checkpoint('VOTE_POOLS',cases=summary,tie='First source occurrence after descending count;fixed before exact runs',truth_not_used_for_order=True)
def grade(tag,la):
 p=packet(la);raw=read(G/'outputs'/(tag+'.json'));ans=answer(la) if la in ('en','fi') else None
 if ans:assert certificate(p,ans['key'],ans['plaintext'])
 # Frozen order4 table is available; no order5 surrogate is constructed.
 import struct
 data=(G/f'lm_{p["language"]}.bin').read_bytes();lp=struct.unpack('<'+'d'*(len(data)//8),data)
 certs=[];best=None;worst=None;readable_samples=[]
 for item in stream(tag):
  w=item['witness'];k=dict(q=w['q'],T=w['T']);assert certificate(p,k,w['plaintext']),(tag,item['rank'])
  correct=sum(x==y for row,truth in zip(w['plaintext'],ans['plaintext']) for x,y in zip(row,truth)) if ans else None
  lm=0;count=0
  for row,crib in zip(w['plaintext'],p['crib']):
   for t,x in enumerate(row):
    if crib[t] is not None:continue
    order=min(4,t+1);off=sum(27**j for j in range(1,order));code=0
    for y in row[t-order+1:t+1]:code=27*code+y
    lm+=lp[off+code];count+=1
  mean=lm/max(1,count);certs.append(dict(rank=item['rank'],correct=correct,unknown_order4_mean=mean,readability_floor_pass=mean>=-2.46,all_nine_reencrypt=True,text_sha256=hashlib.sha256(json.dumps(w['plaintext']).encode()).hexdigest()))
  if ans:best=correct if best is None else max(best,correct);worst=correct if worst is None else min(worst,correct)
  if len(readable_samples)<3:readable_samples.append([''.join(ABC[x] for x in row) for row in w['plaintext']])
 write(G/'outputs'/(tag+'_CERTIFICATES.json'),certs)
 write(G/'outputs'/(tag+'_SAMPLES.json'),readable_samples)
 summary=dict(tag=tag,language=la,distinct_texts=len(certs),certified_completions=raw['certified_completions'],best_correct=best,worst_correct=worst,best_accuracy=best/1027 if best is not None else None,worst_accuracy=worst/1027 if worst is not None else None,rule1360_verdict='ABSTAIN_NO_CERTIFICATE' if not certs else 'UNGRADABLE_S_OUTSIDE_ALLOWLIST',returned=None,truth_S_rank=None,truth_S_rank_reason='Frozen order5S outside explicit read allowlist',all_certificates_legal_and_reencrypt=True,ciphertext_equivalence_to_planted_verified=bool(ans),order4_floor_pass_count=sum(c['readability_floor_pass'] for c in certs),status=raw['status'],nodes=raw['nodes'],failures=raw['failures'],deepest_emissions=raw['deepest_emissions'],deepest_fixed_rows=raw['deepest_fixed_rows'],deepest_fixed_names=raw['deepest_fixed_names'],branching=raw['branching'],scope='Open synthetic development;no owner-gate credit',certificate_stream=pin(G/'outputs'/(tag+'.json.texts.jsonl')) if certs else None)
 checkpoint('GRADE_'+tag,**summary);return summary
def grade_job(tag,la):
 timed([PY,'-B',__file__,'verify',tag,la],'verify_'+tag,180)
 z=read(R/('GRADE_'+tag+'.json'))
 print('GRADED',json.dumps({k:z[k] for k in ('tag','distinct_texts','worst_correct','best_correct','rule1360_verdict','nodes','failures','deepest_emissions','status')}),flush=True)
 return z
def adapter_check():
 controls=[]
 for la in ('en','fi'):
  z=read(G/'outputs'/('adapter_fullkey_'+la+'.json'));w=z['certified_best'];ref=read(EM/'outputs'/('knownkey_'+la+'.json'))['certified_best']
  assert z['distinct_texts']==1 and w['plaintext']==answer(la)['plaintext']
  assert abs(w['lm']-ref['lm'])<1e-9 and abs(w['objective']-ref['objective'])<1e-9
  assert certificate(packet(la),dict(q=w['q'],T=w['T']),w['plaintext'])
  controls.append(dict(language=la,correct=1027,LM_matches_original=True,objective_matches_original=True,physical_reencrypt=True))
 checkpoint('ADAPTER_FULLSIZE',status='PASS',controls=controls)
def stage2():
 assert read(R/'STAGE1.json')['status']=='COMPLETE';beg=clock('stage2_start');calls=[]
 for la in ('en','fi'):
  tag='adapter_fullkey_'+la;run_refill(la,tag,15,answer(la)['key'],branch='mrv')
 timed([PY,'-B',__file__,'adapter_check'],'adapter_check',120)
 for la in ('en','fi','null'):
  tag='V_'+la;run_refill(la,tag,900,votes=G/'inputs'/(la+'_votes.txt'),branch='mrv');calls.append(grade_job(tag,la))
 for k in (1,2,4,6):
  if k==6 and (clock('H6_time_precheck')+750>12300 or clock('H6_stage_precheck')-beg+750>5400):
   checkpoint('H6_SKIPPED',reason='Task time limit;only optionalk6dropped');break
  for la in ('en','fi'):
   p=packet(la);letters=frequency(p)[0][:k];votes=read(G/'outputs'/(la+'_votes.json'))
   key=dict(q=[-1]*29,T=[list(range(29)) if x==0 else votes[x][0] if x in letters else [-1]*29 for x in range(27)])
   tag=f'H{k}_'+la;run_refill(la,tag,300,key,original=True);calls.append(dict(supplied_letters=letters,**grade_job(tag,la)))
 checkpoint('STAGE2',status='COMPLETE_PHYSICAL_COMPARISONS_SELECTION_BLOCKED',seconds=clock('stage2_end')-beg,calls=calls,handoff=False,selection_blocker='Frozen order5S file outside explicit input allowlist. V uses complete whole-row DFS andH uses original complete emitDFS;neither changes pruning or fits a score.')
 assert clock('stage2_cap')-beg<5400
def stage3():
 beg=clock('stage3_start');rows=[];cap=min(480,max(0,(12600-beg-300)/2-15))
 if cap<1:
  checkpoint('STAGE3',status='TIME_LIMIT',rows=[],reason='Insufficient task time after300s closeout reserve');return
 for la in ('en','fi'):
  votes=read(G/'outputs'/(la+'_votes.json'));order=frequency(packet(la))[0];ans=answer(la)
  x=next(x for x in order if votes[x][0]!=ans['key']['T'][x]);key=dict(q=[-1]*29,T=[list(range(29)) if z==0 else votes[x][0] if z==x else [-1]*29 for z in range(27)])
  branch=read(G/'outputs'/('V_'+la+'.json.branches.json'))
  first=next((b for b in branch['votes'] if b['letter']==x and b['choice']==0),None)
  v=read(G/'outputs'/('V_'+la+'.json'))
  v_diagnostic=dict(first_wrong_letter=x,branch=first,refuted=bool(first and first['refuted'] and v['distinct_texts']==0),qualification='The raw native refuted field means branch exhaustion. It is counted as logical refutation here only when the complete V run contains zero certificates. Maxdepth is global, not a local depth bound.')
  tag='wrong_first_'+la;run_refill(la,tag,cap,key,original=True);z=grade_job(tag,la)
  rows.append(dict(language=la,letter='SPACE' if x==26 else ABC[x],row=x,nodes_below_wrong_seed=z['nodes'],refuted=z['status']=='UNSAT',status=z['status'],deepest_emissions=z['deepest_emissions'],V_subtree=v_diagnostic,interpretation='A wrong planted row can still admit equivalent texts;only exhaustiveUNSAT counts as refutation.'))
 checkpoint('STAGE3',status='COMPLETE',rows=rows,seconds=clock('stage3_end')-beg,cap_per_call=cap)
def close():
 method=read(R/'METHOD.json')
 for name in ('inherited_source','original_binary','vote_binary','annealer'):
  expected=method[name];assert pin(ROOT/expected['path'])==expected,('frozen pin changed',name)
 events=[json.loads(line) for line in (R/'CHILDREN.jsonl').open()];launched=[z['pid'] for z in events if z['event']=='launch'];reaped=[z['pid'] for z in events if z['event']=='reap'];assert collections.Counter(launched)==collections.Counter(reaped)
 active=set();maximum=0
 for z in events:
  if z['event']=='launch':active.add(z['pid']);maximum=max(maximum,len(active))
  else:active.remove(z['pid'])
 assert not active and maximum==1
 pins=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p)]
 write(R/'BULK_MANIFEST.json',dict(files=pins,scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('as1384_*')) if p.is_file()],bytes=sum(p['bytes'] for p in pins),regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/as1384_setup.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/as1384_run.py stage0','/Users/vycdev/eyeloop/venv/bin/python -B scripts/as1384_run.py stage1','/Users/vycdev/eyeloop/venv/bin/python -B scripts/as1384_run.py stage2','/Users/vycdev/eyeloop/venv/bin/python -B scripts/as1384_run.py stage3','/Users/vycdev/eyeloop/venv/bin/python -B scripts/as1384_run.py final'],replay_warning='Retain historical receipts; do not reset the current START or overwrite sealed outputs. Re-materialize in an empty task output tree using the same spent plants. Time-limited endpoints vary with machine load.',dependencies='Python3.12,clang++;saved1334and1321and1379allowlistedpublicsyntheticfiles;no fresh inputs',time_limited=True))
 checkpoint('CLOSE',all_children_reaped=True,peak_rss_bytes=max(z.get('peak_rss_bytes',0) for z in events),children=len(launched),one_numerical_worker=True,threads=1,Eye_access=False,fresh_access=False,gate_credit=0,handoff=False)
 progress=read(R/'PROGRESS.json') if (R/'PROGRESS.json').exists() else {}
 progress.update(stage='Research complete; closeout and Git publication remain',all_children_reaped=True,awake_seconds=time.monotonic()-START['start_awake'],next_actions=['Inspect readability outputs;finish compact report','Run staged artifact budget;commit only owned files;rebase/push origin main'])
 write(R/'PROGRESS.json',progress)
def final():
 timed([PY,'-B',ROOT/'scripts/as1384_finish.py'],'final_certifier_and_report',180)
 close()
if __name__=='__main__':
 if sys.argv[1]=='verify':grade(*sys.argv[2:])
 else:globals()[sys.argv[1]]()
