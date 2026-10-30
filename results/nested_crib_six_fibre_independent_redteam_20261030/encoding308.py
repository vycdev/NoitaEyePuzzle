#!/usr/bin/env python3
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[v]='1'
import itertools,random,json,hashlib,time,datetime,sys,multiprocessing
from pathlib import Path
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Cadical195
ROOT=Path(__file__).resolve().parent; G=ROOT/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-29T20:58:15+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
 with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_s':elapsed})+'\n')
 if elapsed>=10800:raise RuntimeError('deadline')
 return elapsed
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p):return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def actions(n,reads,a):
 out=[]
 for cyc in [()] + [v for x,y,z in itertools.combinations(range(n),3) for v in ((x,y,z),(x,z,y))]:
  t=list(range(n))
  for i,x in enumerate(cyc):t[x]=cyc[(i+1)%3]
  if all((t[r]+1)%n!=reads[a] for r in reads):out.append(t)
 return out
def inv(t):
 q=[0]*len(t)
 for i,x in enumerate(t):q[x]=i
 return q
def reader(p,h,a):return p['reads'][a if p['mode']=='K0' else (sum(h)-a)%len(p['reads'])]
def gather(p,k,trace=False):
 n=p['n'];f=next(i for i in range(n) if i not in p['reads']);out=[];guards=[]
 for word in p['words']:
  d=k['deck'][:];h=[];last=None;row=[];g=[]
  for a in word:
   r=reader(p,h,a);active=last is not None and d[r]==last;row.append(d[f if active else r]);g.append(active)
   last=row[-1];t=k['actions'][a];d=[d[(t[x]+1)%n] for x in range(n)];h=(h+[a])[-3:]
  out.append(row);guards.append(g)
 return (out,guards) if trace else out
def scatter_decode(p,k):
 n=p['n'];f=next(i for i in range(n) if i not in p['reads']);out=[];encoded=[];guards=[]
 for word,ct in zip(p['words'],p['cipher']):
  pos=inv(k['deck']);h=[];last=None;w=[];row=[];gs=[]
  for a,c in zip(word,ct):
   r=reader(p,h,a);active=last is not None and pos[last]==r;site=f if active else r
   row.append(pos.index(site));gs.append(active)
   # Decode by the Latin inverse using observed ciphertext and prior output.
   candidates=[x for x in range(len(p['reads'])) if pos[c]==(f if last is not None and pos[last]==reader(p,h,x) else reader(p,h,x))]
   if len(candidates)!=1:return None
   decoded=candidates[0];w.append(decoded);q=inv(k['actions'][decoded]);pos=[q[(v-1)%n] for v in pos];last=c;h=(h+[decoded])[-3:]
  out.append(w);encoded.append(row);guards.append(gs)
 return out,encoded,guards
def audit(p,k):
 try:
  n=p['n'];rs=p['reads'];ts=k['actions']
  if sorted(k['deck'])!=list(range(n)) or len(ts)!=len(rs) or p['shuffle']!=[(i+1)%n for i in range(n)]:return False
  if any(t not in actions(n,rs,a) for a,t in enumerate(ts)):return False
  decoded=scatter_decode(p,k)
  return decoded is not None and decoded[0]==p['words'] and decoded[1]==p['cipher'] and gather(p,k,True)==(p['cipher'],decoded[2])
 except (ValueError,IndexError,KeyError,TypeError,StopIteration):return False
def plant(n,a,seed):
 rng=random.Random(seed);rs=[2*i for i in range(a)];key={'deck':rng.sample(range(n),n),'actions':[rng.choice(actions(n,rs,i)) for i in range(a)]}
 prefix=[i%a for i in range(8)];shared=[rng.randrange(a) for _ in range(8)];words=[]
 for length,k in zip((40,48,56),(16,16,8)):
  words.append((prefix+shared)[:k]+[rng.randrange(a) for _ in range(length-k)])
 return {'n':n,'reads':rs,'shuffle':[(i+1)%n for i in range(n)],'words':words},key
def packet(base,key,mode):
 p={**base,'mode':mode};p['cipher']=gather(p,key);return p
def _solve(p,key=None,conn=None):
 if p.get('_exit'):os._exit(23)
 start=time.monotonic();n=p['n'];rs=p['reads'];f=next(i for i in range(n) if i not in rs);pool=IDPool();clauses=[]
 def v(*x):return pool.id(x)
 def exactly(xs):clauses.extend(CardEnc.equals(xs,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
 ls=[actions(n,rs,a) for a in range(len(rs))]
 for a,rows in enumerate(ls):
  choices=[v('a',a,j) for j in range(len(rows))];exactly(choices)
  for x in range(n):
   maps=[v('m',a,x,y) for y in range(n)];exactly(maps)
   for j,t in enumerate(rows):clauses.append([-choices[j],maps[inv(t)[(x-1)%n]]])
 initial=[[v('i',c,x) for x in range(n)] for c in range(n)]
 for row in initial:exactly(row)
 for x in range(n):exactly([initial[c][x] for c in range(n)])
 if key is not None:
  for c,x in enumerate(inv(key['deck'])):clauses.append([initial[c][x]])
  for a,t in enumerate(key['actions']):clauses.append([v('a',a,ls[a].index(t))])
 for b,(word,ct) in enumerate(zip(p['words'],p['cipher'])):
  # Each output card is needed at its own emission and at the following guard query.
  states={}
  for c in set(ct):
   last=min(len(ct)-1,max(i for i,z in enumerate(ct) if z==c)+1);states[c]=[initial[c]]
   for tick in range(last):
    old=states[c][-1];new=[v('p',b,c,tick+1,x) for x in range(n)];exactly(new)
    for x in range(n):
     for y in range(n):clauses.append([-old[x],-v('m',word[tick],x,y),new[y]])
    states[c].append(new)
  h=[]
  for tick,(a,c) in enumerate(zip(word,ct)):
   r=reader(p,h,a);cur=states[c][tick]
   if tick==0:clauses.append([cur[r]])
   else:
    prev=states[ct[tick-1]][tick];clauses.extend([[-prev[r],cur[f]],[prev[r],cur[r]]])
   h=(h+[a])[-3:]
 build=time.monotonic()-start
 if conn:conn.send(('built',{'build_s':build,'variables':pool.top,'clauses':len(clauses)}))
 t=time.monotonic();sol=Cadical195(bootstrap_with=clauses);load=time.monotonic()-t
 if conn:conn.send(('loaded',{'load_s':load}))
 t=time.monotonic();status=sol.solve();search=time.monotonic()-t
 out={'status':'SAT' if status else 'UNSAT_UNCERTIFIED','build_s':build,'load_s':load,'search_s':search,'variables':pool.top,'clauses':len(clauses),'stats':sol.accum_stats()}
 if status:
  m=set(z for z in sol.get_model() if z>0);pos=[next(x for x in range(n) if initial[c][x] in m) for c in range(n)]
  out['key']={'deck':inv(pos),'actions':[rows[next(j for j in range(len(rows)) if v('a',a,j) in m)] for a,rows in enumerate(ls)]}
 sol.delete();return out
def solve(p,cap=300,whole=330,key=None):
 ctx=multiprocessing.get_context('fork');parent,child=ctx.Pipe(False)
 def work():
  try:child.send(('result',_solve(p,key,child)))
  except BaseException as e:child.send(('error',repr(e)))
  finally:child.close()
 proc=ctx.Process(target=work);t=time.monotonic();proc.start();child.close();info={'build_s':None,'load_s':None,'search_s':None,'variables':None,'clauses':None,'stats':{}};started=None;out=None
 try:
  while True:
   now=time.monotonic();remaining=min(whole-(now-t),cap-(now-started) if started else whole)
   if remaining<=0:
    info['status']='UNKNOWN';info['timeout_phase']='search' if started else 'build_or_load';info['search_s']=min(cap,now-started) if started else None;out=info;break
   if parent.poll(min(remaining,1)):
    try:kind,data=parent.recv()
    except EOFError:break
    if kind=='built':info.update(data)
    elif kind=='loaded':info.update(data);started=time.monotonic()
    elif kind=='result':out=data;break
    else:info['error']=data;break
   elif not proc.is_alive():break
 finally:
  if proc.is_alive():proc.terminate()
  proc.join();parent.close()
 if out is None:out={**info,'status':'INTERRUPTED','exitcode':proc.exitcode}
 out['whole_s']=time.monotonic()-t;return out
def final(p,path):
 try:
  out=json.loads(path.read_text());s=out['status']
  if s=='SAT':return 'VALID' if audit(p,out['key']) else 'BAD_WITNESS'
  return s if s in ('UNKNOWN','UNSAT_UNCERTIFIED','INTERRUPTED') else 'BAD_STATUS'
 except (ValueError,KeyError,TypeError,OSError):return 'INVALID_FILE'
def rebuild(rows):
 if len(rows)!=16 or len({(x['seed'],x['mode']) for x in rows})!=16:raise ValueError('missing or duplicate')
 result=[]
 for row in rows:
  p=json.loads((G/row['packet']).read_text());path=G/row['output']
  if digest(path)!=row['hash']:raise ValueError('hash mismatch')
  t=time.monotonic();status=final(p,path);validation=time.monotonic()-t
  if status not in ('VALID','UNKNOWN','UNSAT_UNCERTIFIED'):raise ValueError(status)
  result.append({**row,'verification':status,'validation_s':validation})
 return result
def prepare():
 clock('before barrier');n=4;rs=[0,2];keys=[{'deck':list(d),'actions':list(aa)} for d in itertools.permutations(range(n)) for aa in itertools.product(*(actions(n,rs,a) for a in range(2)))];assert len(keys)==600
 catalogue=[[[0,0,1,0],[1,1,0]],[[0,1],[1,0]],[[1,1,1],[1,1]],[[0],[1]]];results=[]
 for mode in ('K0','LF4'):
  n=4
  for words in catalogue:
   base={'n':n,'reads':rs,'shuffle':[1,2,3,0],'words':words,'mode':mode};fibers={}
   for k in keys:
    c=gather(base,k);fibers.setdefault(tuple(tuple(r) for r in c),[]).append(k)
   # Full projection enumeration by blocking each extracted key in a single solver is
   # equivalent to checking each of the 600 fully fixed key assignments.
   chosen=[next(iter(fibers)),max(fibers,key=lambda x:len(fibers[x]))]
   for c in dict.fromkeys(chosen):
    p={**base,'cipher':[list(row) for row in c]};truth=fibers[c];sat=[]
    for k in keys:
     r=_solve(p,k)
     if r['status']=='SAT':assert audit(p,r['key']);sat.append(k)
    assert sat==truth
    results.append({'mode':mode,'words':words,'fiber_size':len(truth),'projected_keys_checked':600})
   empty=next((x for x in itertools.product(range(n),repeat=sum(map(len,words))) if tuple(tuple(x[sum(map(len,words[:i])):sum(map(len,words[:i+1]))]) for i in range(len(words))) not in fibers),None)
   assert empty is not None
   cs=[];offset=0
   for w in words:cs.append(list(empty[offset:offset+len(w)]));offset+=len(w)
   assert solve({**base,'cipher':cs},5,10)['status']=='UNSAT_UNCERTIFIED'
  for n in (5,6):
   rr=[0,2];aa=next((x,y) for x in actions(n,rr,0) for y in actions(n,rr,1) if [x[y[i]] for i in range(n)]!=[y[x[i]] for i in range(n)])
   k={'deck':list(range(n)),'actions':list(aa)};base={'n':n,'reads':rr,'shuffle':[(i+1)%n for i in range(n)],'words':[[0,1,0,1,1,0],[1,0,1,0]]};p=packet(base,k,mode);assert audit(p,k) and solve(p,10,15,k)['status']=='SAT'
 # Guard active/inactive, all history lengths, corruption, reset and wrong LF reader checks.
 base,k=plant(8,3,308000010);p=packet(base,k,'LF4');_,gs=gather(p,k,True);assert any(map(any,gs)) and any(not z for row in gs for z in row)
 bad={**p,'cipher':[row[:] for row in p['cipher']]};bad['cipher'][0][0]=(bad['cipher'][0][0]+1)%8;assert not audit(bad,k)
 path=G/'rehearsal.json';r=solve(p,30,35,k);dump(path,r);assert final(p,path)=='VALID'
 for s in ('UNKNOWN','UNSAT_UNCERTIFIED','INTERRUPTED'):
  dump(path,{'status':s});digest(path);assert final(p,path)==s
 dump(path,{'status':'SAT','key':{'deck':[0]*8,'actions':k['actions']}});digest(path);assert final(p,path)=='BAD_WITNESS'
 path.write_text('{');assert final(p,path)=='INVALID_FILE';path.unlink();assert final(p,path)=='INVALID_FILE'
 assert solve({'_exit':True},1,2)['status']=='INTERRUPTED';assert solve(p,0.000001,10)['status']=='UNKNOWN'
 # Main aggregation route, every status branch, and independent rejection of changed hash.
 entries=[]
 for i in range(8):
  for mode in ('K0','LF4'):
   pp=packet(base,k,mode);pn=f'reh_packet_{i}_{mode}.json';on=f'reh_out_{i}_{mode}.json';dump(G/pn,pp)
   out=solve(pp,30,35,k) if i==0 else {'status':('UNKNOWN' if i%2 else 'UNSAT_UNCERTIFIED')};dump(G/on,out);entries.append({'seed':i,'mode':mode,'packet':pn,'output':on,'hash':digest(G/on)})
 assert len(rebuild(entries))==16
 for invalid in (entries[:-1],entries+[entries[0]]):
  try:rebuild(invalid);raise AssertionError('accepted bad rows')
  except ValueError:pass
 row=entries[0];dump(G/row['output'],{'status':'SAT','key':{'deck':[0]*8,'actions':k['actions']}});row['hash']=digest(G/row['output'])
 try:rebuild(entries);raise AssertionError('accepted invalid witness')
 except ValueError:pass
 # Guard, timing and history mutants compared over keys, including reset.
 def mutant(p,k,kind):
  out=[];n=p['n'];f=next(x for x in range(n) if x not in p['reads']);d=k['deck'][:];h=[];last=None
  for word in p['words']:
   if kind!='reset':d=k['deck'][:];h=[];last=None
   row=[]
   for a in word:
    r=p['reads'][((sum(h)+a) if kind=='sign' else ((sum(h[-2:])-a) if kind=='history' else (sum(h)-a)))%len(p['reads'])];t=k['actions'][a]
    if kind=='timing':d=[d[(t[x]+1)%n] for x in range(n)]
    active=last is not None and d[r]==last and kind!='guard';row.append(d[f if active else r]);last=row[-1]
    if kind!='timing':d=[d[(t[x]+1)%n] for x in range(n)]
    h=(h+[a])[-3:]
   out.append(row)
  return out
 mutants={name:mutant(p,k,name)!=p['cipher'] for name in ('sign','history','guard','timing','reset')};assert all(mutants.values())
 dump(ROOT/'BARRIER.json',{'legal_keys':600,'catalogue':catalogue,'fiber_projections':results,'empty_fibers_each_catalogue':True,'noncommuting_N5_N6_both_readers':True,'guard_active_and_inactive':True,'history_lengths':[0,1,2,3],'mutants_rejected':mutants,'corruption_rejected':True,'routes':'SAT, UNKNOWN, UNSAT_UNCERTIFIED, interrupted, invalid witness with recomputed hash, truncated, missing, duplicate, real timeout and nonzero exit passed'});clock('barrier checkpoint')
def pilot():
 clock('before pilots');rows=[]
 for mode in ('K0','LF4'):
  base,k=plant(8,3,308000001);p=packet(base,k,mode);r=solve(p,60,70);assert r['status']=='SAT' and audit(p,r['key']);rows.append({'mode':mode,'type':'unknown',**{x:y for x,y in r.items() if x!='key'}})
  for n,a in ((12,4),(16,5),(20,6)):
   base,k=plant(n,a,308000100+n);p=packet(base,k,mode);r=solve(p,60,70,k);assert r['status']=='SAT' and audit(p,r['key']);rows.append({'mode':mode,'n':n,'type':'supplied',**{x:y for x,y in r.items() if x!='key'}})
   q={**p,'words':[p['words'][0],p['words'][0]],'cipher':[p['cipher'][0],p['cipher'][0][:]]};q['cipher'][1][0]=(q['cipher'][1][0]+1)%n;r=solve(q,60,70);assert r['status']=='UNSAT_UNCERTIFIED';rows.append({'mode':mode,'n':n,'type':'contradiction',**r})
 dump(ROOT/'PILOT.json',{'rows':rows,'pass':True});clock('pilots checkpoint')
def main():
 clock('before freeze');assert (ROOT/'BARRIER.json').exists() and json.loads((ROOT/'PILOT.json').read_text())['pass'];remaining=10800-clock('forecast')
 forecast=16*330+1200+300
 if remaining<forecast:
  dump(ROOT/'FORECAST_BLOCK.json',{'remaining_s':remaining,'required_s':forecast});return
 import pysat
 protocol={'freeze_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'code':digest(Path(__file__)),'barrier':digest(ROOT/'BARRIER.json'),'pilot':digest(ROOT/'PILOT.json'),'seeds':list(range(308100000,308100008)),'shapes':[[12,4]]*3+[[16,5]]*3+[[20,6]]*2,'order':['K0','LF4'],'solver':'Cadical195, one worker, no key hints','solver_cap_s':300,'whole_case_cap_s':330,'forecast_s':forecast,'remaining_s':remaining,'pysat':pysat.__version__,'word_law':'274 plant, lengths 40/48/56','prior':'274 identity/3-cycle, universal reader ejection inequality','status':'SAT requires independent witness; UNSAT uncertified; caps UNKNOWN'}
 dump(ROOT/'PROTOCOL.json',protocol);clock('freeze checkpoint');rows=[]
 for seed,(n,a) in zip(protocol['seeds'],protocol['shapes']):
  base,k=plant(n,a,seed)
  for mode in protocol['order']:
   clock(f'before {seed} {mode}');p=packet(base,k,mode);pn=f'packet_{seed}_{mode}.json';on=f'output_{seed}_{mode}.json';dump(G/pn,p);p=json.loads((G/pn).read_text());r=solve(p);dump(G/on,r)
   rows.append({'seed':seed,'mode':mode,'packet':pn,'output':on,'hash':digest(G/on),**{x:y for x,y in r.items() if x!='key'}});clock(f'checkpoint {seed} {mode}')
 dump(ROOT/'OUTPUT_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':rows});clock('outputs sealed')
 audited=rebuild(json.loads((ROOT/'OUTPUT_SEAL.json').read_text())['rows'])
 for row in audited:
  p=json.loads((G/row['packet']).read_text());base,key=plant(p['n'],len(p['reads']),row['seed']);assert packet(base,key,row['mode'])==p
  out=json.loads((G/row['output']).read_text());row['seed_replay']=True
  if row['verification']=='VALID':
   row['exact_key']=out['key']==key;row['guard_activations']=sum(map(sum,gather(p,out['key'],True)[1]));row['ticks']=sum(map(len,p['words']))
 dump(G/'clean_aggregate.json',audited);dump(ROOT/'AUDIT.json',{'rows':audited,'aggregate':digest(G/'clean_aggregate.json')});clock('audit checkpoint')
def manifest():
 dump(ROOT/'GENERATED_MANIFEST.json',{'files':[{'path':str(p.relative_to(ROOT)),**digest(p)} for p in sorted(G.rglob('*')) if p.is_file()]});clock('manifest checkpoint')
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='prepare':prepare();pilot()
 elif mode=='main':main()
 elif mode=='manifest':manifest()
 else:raise ValueError(mode)
