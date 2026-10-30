#!/usr/bin/env python3
"""Step332 serial synthetic equality-crib SAT experiment and validation."""
import os
for z in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[z]='1'
import datetime,hashlib,itertools,json,math,multiprocessing,random,statistics,sys,time
from pathlib import Path
import encoding308 as enc
from cnf import build
from physical import replay
from pysat.solvers import Cadical195
H=Path(__file__).resolve().parent;G=H/'generated';G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-29T21:49:15+00:00');MODES=('K0','LF4');LEVELS=('C0','C1','C2')

def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p):return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();r={'stage':stage,'utc':now.isoformat(),'awake_s':e,'remaining_s':14400-e}
 with (H/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 if e>14400:raise TimeoutError('four-hour hard limit')
 return r

def cribmap(l):return [[0,0,1,0,max(1,l//5)],[0,0,2,0,max(1,l//10)],[1,l//2,2,l-max(1,l//4),max(1,l//4)]]
def make(n,A,l,seed):
 rng=random.Random(seed);rs=[2*a for a in range(A)];key={'deck':rng.sample(range(n),n),'actions':[rng.choice(enc.actions(n,rs,a)) for a in range(A)]};eq=cribmap(l)
 words=[[rng.randrange(A) for _ in range(l)] for _ in range(3)]
 for b,i,d,j,L in eq:words[d][j:j+L]=words[b][i:i+L]
 base={'n':n,'reads':rs,'shuffle':[(x+1)%n for x in range(n)],'words':words}
 nr=random.Random(seed+1000000000);nk={'deck':nr.sample(range(n),n),'actions':[nr.choice(enc.actions(n,rs,a)) for a in range(A)]}
 for attempt in range(100000):
  nw=[[nr.randrange(A) for _ in range(l)] for _ in range(3)]
  if all(nw[b][i:i+L]!=nw[d][j:j+L] for b,i,d,j,L in eq):break
 else:raise RuntimeError('null rejection sampler exhausted')
 nb={**base,'words':nw}
 return base,key,nb,nk

def packet(base,key,mode,level,original):
 p={k:v for k,v in base.items() if k!='words'};p['mode']=mode;p['cipher']=enc.gather({**base,'mode':mode},key);l=len(base['words'][0]);p['equalities']=cribmap(l) if level!='C0' else [];p['known']=[[0,t,a] for t,a in enumerate(original['words'][0][:4])] if level=='C2' else []
 return p

def signature(p,key,words):
 pos=enc.inv(key['deck']);obs=sorted(set(itertools.chain.from_iterable(p['cipher'])))
 return (tuple(pos[c] for c in obs),tuple(tuple(t) for t in key['actions']),tuple(tuple(w) for w in words))
def rename_signature(sig):
 pos,acts,words=sig;A=len(acts);candidates=[]
 for perm in itertools.permutations(range(A)):
  a=[None]*A
  for x,t in enumerate(acts):a[perm[x]]=t
  candidates.append((pos,tuple(a),tuple(tuple(perm[x] for x in w) for w in words)))
 return min(candidates)

def decode(p,key):
 # Independent inverse by physical card locations, no encoder calls or supplied text.
 n=p['n'];rs=p['reads'];A=len(rs);fallback=min(set(range(n))-set(rs));qi=[]
 for t in key['actions']:
  inv=[0]*n
  for i,j in enumerate(t):inv[j]=i
  qi.append(inv)
 initial=[0]*n
 for i,c in enumerate(key['deck']):initial[c]=i
 words=[]
 for ct in p['cipher']:
  pos=initial[:];h=[];prev=None;word=[]
  for c in ct:
   r=pos[c]
   if prev is not None and r==fallback:
    r=pos[prev]
   if r not in rs:return None
   if prev is not None and pos[prev]==r and pos[c]!=fallback:return None
   z=rs.index(r);a=z if p['mode']=='K0' else (sum(h)-z)%A
   word.append(a);pos=[qi[a][(x-1)%n] for x in pos];h=(h+[a])[-3:];prev=c
  words.append(word)
 return words

def validate(p,witness):
 k=witness['key'];w=witness['words'];full={**p,'words':w}
 assert len(w)==len(p['cipher']) and all(len(a)==len(b) for a,b in zip(w,p['cipher']))
 assert all(0<=a<len(p['reads']) for row in w for a in row)
 assert enc.audit(full,k);phys=replay(full,k);assert decode(p,k)==w
 # K0 emits at r(a); legal T_a sends that card outside every bank site.
 # First tick has no previous card, so induction makes its guard identically0.
 if p['mode']=='K0':assert phys['guard_activations']==0
 assert all(w[b][i:i+L]==w[d][j:j+L] for b,i,d,j,L in p['equalities'])
 assert all(w[b][t]==a for b,t,a in p['known'])
 return phys

def worker(p,conn,cap,fixed):
 try:
  priority='nice+10'
  try:os.nice(10)
  except PermissionError:priority='sandbox denied nice+10; one serial worker'
  t=time.monotonic();c=build(p,fixed);conn.send(('build',{'build_s':time.monotonic()-t,'variables':c['pool'].top,'clauses':len(c['clauses']),'priority':priority}));t=time.monotonic()
  with Cadical195(bootstrap_with=c['clauses']) as s:
   conn.send(('load',{'load_s':time.monotonic()-t}));q=0
   while True:
    t=time.monotonic();sat=s.solve();qs=time.monotonic()-t
    if not sat:conn.send(('done',{'count_exact':True,'stats':s.accum_stats(),'last_query_s':qs}));return
    positive=set(x for x in s.get_model() if x>0);pos=[next(x for x,v in enumerate(row) if v in positive) for row in c['initial']];idx=[next(j for j,v in enumerate(row) if v in positive) for row in c['choices']];words=[[next(a for a,v in enumerate(row) if v in positive) for row in body] for body in c['words']]
    key={'deck':enc.inv(pos),'actions':[rows[j] for rows,j in zip(c['actions'],idx)]};conn.send(('witness',{'key':key,'words':words,'query_s':qs,'stats':s.accum_stats()}));q+=1
    block=[-c['initial'][x][pos[x]] for x in sorted(set(itertools.chain.from_iterable(p['cipher'])))]+[-row[j] for row,j in zip(c['choices'],idx)]+[-c['words'][b][t][a] for b,w in enumerate(words) for t,a in enumerate(w)]
    s.add_clause(block)
    if q>=cap:conn.send(('done',{'count_exact':False,'count_cap':True,'stats':s.accum_stats()}));return
 except BaseException as e:conn.send(('error',{'error':repr(e)}))
 finally:conn.close()

def solve(p,seconds=60,class_cap=256,fixed=None):
 ctx=multiprocessing.get_context('fork');parent,child=ctx.Pipe(False);proc=ctx.Process(target=worker,args=(p,child,class_cap,fixed));start=time.monotonic();out={'witnesses':[],'count_exact':False,'class_cap':class_cap};proc.start();child.close()
 try:
  while True:
   left=seconds-(time.monotonic()-start)
   if left<=0:out['status']='TIME_CAPPED';break
   if parent.poll(min(left,.5)):
    try:kind,data=parent.recv()
    except EOFError:out.update(status='ERROR',error='EOF');break
    if kind=='witness':out['witnesses'].append(data)
    elif kind=='done':out.update(data);out['status']='EXHAUSTED' if data['count_exact'] else 'COUNT_CAPPED';break
    elif kind=='error':out.update(data,status='ERROR');break
    else:out.update(data)
   elif not proc.is_alive():out.update(status='ERROR',error='worker exited');break
 finally:
  if proc.is_alive():proc.terminate()
  proc.join();parent.close()
 out['whole_s']=time.monotonic()-start;out['classes_found']=len(out['witnesses']);out['bits_left']=math.log2(out['classes_found']) if out['classes_found'] else None;out['bits_relation']='=' if out['count_exact'] else '>='
 out['seconds_per_class']=out['whole_s']/out['classes_found'] if out['classes_found'] else None;out['query_seconds_per_class']=sum(w['query_s'] for w in out['witnesses'])/out['classes_found'] if out['classes_found'] else None
 return out

def case_limit(seconds,level,kind):
 return float(seconds[f'{level}/{kind}']) if isinstance(seconds,dict) else float(seconds)

def run(label,seeds,n,A,l,seconds=60,levels=LEVELS,stop_at=None,include_null=True):
 rows=[]
 for pair,seed in enumerate(seeds):
  base,key,nb,nk=make(n,A,l,seed)
  for level in levels:
   for mode in (MODES if pair%2==0 else MODES[::-1]):
    for kind,bb,kk in ([('plant',base,key),('null',nb,nk)] if include_null else [('plant',base,key)]):
     now=clock(f'{label} before {pair} {mode} {level} {kind}');limit=case_limit(seconds,level,kind)
     if stop_at:limit=min(limit,stop_at-time.monotonic())
     limit=min(limit,now['remaining_s']-900)
     if limit<=0:raise TimeoutError('stage or delivery reserve reached')
     p=packet(bb,kk,mode,level,base);stem=f'{label}_{seed}_{mode}_{level}_{kind}';pp=G/(stem+'_packet.json');op=G/(stem+'_output.json');dump(pp,p);out=solve(json.loads(pp.read_text()),limit);dump(op,out)
     if out['status']=='ERROR':raise RuntimeError(out)
     rows.append({'pair':pair,'seed':seed,'n':n,'A':A,'l':l,'mode':mode,'level':level,'kind':kind,'packet':pp.name,'packet_hash':digest(pp),'output':op.name,'output_hash':digest(op)})
     dump(G/(label+'_checkpoint.json'),rows);clock(f'{label} checkpoint {pair} {mode} {level} {kind}')
 seal={'label':label,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':rows};dump(H/(label.upper()+'_SEAL.json'),seal);return seal

def grade(seal):
 rows=[]
 for e in seal['rows']:
  pp=G/e['packet'];op=G/e['output'];assert digest(pp)==e['packet_hash'] and digest(op)==e['output_hash'];p=json.loads(pp.read_text());o=json.loads(op.read_text());base,k,nb,nk=make(e['n'],e['A'],e['l'],e['seed']);bb,kk=(base,k) if e['kind']=='plant' else (nb,nk);assert packet(bb,kk,e['mode'],e['level'],base)==p
  assert o['status'] in ('EXHAUSTED','TIME_CAPPED','COUNT_CAPPED');assert o['classes_found']==len(o['witnesses']);assert o['count_exact']==(o['status']=='EXHAUSTED');assert o['classes_found']<=o['class_cap'];assert o['bits_left']==(math.log2(o['classes_found']) if o['classes_found'] else None);assert o['bits_relation']==('=' if o['count_exact'] else '>=')
  sigs=[];acc=[];ticks=0;guards=0
  for w in o['witnesses']:
   phys=validate(p,w);ticks+=phys['ticks'];guards+=phys['guard_activations'];sigs.append(signature(p,w['key'],w['words']));acc.append(sum(x==y for r,s in zip(w['words'],bb['words']) for x,y in zip(r,s))/(3*e['l']))
  assert len(sigs)==len(set(sigs))
  if e['kind']=='plant':validate(p,{'key':k,'words':base['words']})
  # Null generating key is valid before applying original cribs; no assumption it survives.
  validate({**p,'equalities':[],'known':[]},{'key':kk,'words':bb['words']})
  exact=o['count_exact'];num=len(sigs);planted=signature(p,kk,bb['words']) in sigs
  row={**e,**{x:y for x,y in o.items() if x!='witnesses'},'planted_class_enumerated':planted,'generating_class_feasible':e['kind']=='plant' or all(bb['words'][b][i:i+L]==bb['words'][d][j:j+L] for b,i,d,j,L in p['equalities']) and all(bb['words'][b][t]==a for b,t,a in p['known']),'minimum_accuracy_all_classes':min(acc) if exact and num else None,'minimum_accuracy_enumerated':min(acc) if num else None,'renaming_classes_found':len(set(rename_signature(s) for s in sigs)),'renaming_count_relation':'=' if exact else '>=','physical_ticks':ticks,'guard_activations':guards,'seed_replay':True}
  if exact and e['kind']=='plant':assert planted
  rows.append(row)
 return rows

def summarize(rows):
 cells=[];verdicts={}
 for mode in MODES:
  for level in LEVELS:
   x=[r for r in rows if r['mode']==mode and r['level']==level and r['kind']=='plant'];null=[r for r in rows if r['mode']==mode and r['level']==level and r['kind']=='null']
   cells.append({'mode':mode,'level':level,'classes':[r['classes_found'] for r in x],'relations':[r['bits_relation'] for r in x],'bits_left':[r['bits_left'] for r in x],'renaming_classes':[r['renaming_classes_found'] for r in x],'exact_sets':sum(r['count_exact'] for r in x),'capped':sum(not r['count_exact'] for r in x),'planted_enumerated':sum(r['planted_class_enumerated'] for r in x),'min_accuracy_all':[r['minimum_accuracy_all_classes'] for r in x],'min_accuracy_seen':[r['minimum_accuracy_enumerated'] for r in x],'null_UNSAT':sum(r['count_exact'] and r['classes_found']==0 for r in null),'null_capped':sum(not r['count_exact'] for r in null),'n':len(x)})
  c={c['level']:c for c in cells if c['mode']==mode}
  def passes(c):return sum(a is not None and a>=.98 for a in c['min_accuracy_all'])>=9 and c['null_UNSAT']>=9
  verdicts[mode]='CAPPED' if c['C1']['capped']>4 else 'CRIBS_IDENTIFY' if passes(c['C1']) else 'CRIBS_PARTIAL' if passes(c['C2']) else 'CRIBS_INSUFFICIENT'
 paired=[]
 for level in LEVELS:
  details=[]
  for i in sorted(set(r['pair'] for r in rows)):
   rr={r['mode']:r for r in rows if r['pair']==i and r['level']==level and r['kind']=='plant'}
   if len(rr)==2:
    k,l=rr['K0'],rr['LF4'];details.append({'pair':i,'K0':k['classes_found'],'LF4':l['classes_found'],'both_exact':k['count_exact'] and l['count_exact'],'LF_minus_K0':l['classes_found']-k['classes_found'] if k['count_exact'] and l['count_exact'] else None})
  paired.append({'level':level,'pairs':details})
 return {'verdicts':verdicts,'cells':cells,'paired':paired,'physical_ticks':sum(r['physical_ticks'] for r in rows),'seed_replays':len(rows),'readable_text':False}

def write_report(rows,path):
 s=summarize(rows);lines=['|Reader|Level|Classes (exact =; capped ≥)|Bits left|Renaming classes|Complete/capped|Planted seen|Worst full-set accuracy|Null UNSAT/caps|','|---|---|---|---|---|---|---|---|---|']
 for c in s['cells']:
  counts=','.join(('' if r=='=' else '≥')+str(n) for n,r in zip(c['classes'],c['relations']));bits=','.join(('' if r=='=' else '≥')+(f'{n:.4g}' if n is not None else '?') for n,r in zip(c['bits_left'],c['relations']));acc=[v for v in c['min_accuracy_all'] if v is not None]
  lines.append(f"|{c['mode']}|{c['level']}|{counts}|{bits}|{c['renaming_classes']}|{c['exact_sets']}/{c['capped']}|{c['planted_enumerated']}/{c['n']}|{min(acc):.6f}"+f"|{c['null_UNSAT']}/{c['null_capped']}|" if acc else f"|{c['mode']}|{c['level']}|{counts}|{bits}|{c['renaming_classes']}|{c['exact_sets']}/{c['capped']}|{c['planted_enumerated']}/{c['n']}|UNKNOWN|{c['null_UNSAT']}/{c['null_capped']}|")
 path.write_text('\n'.join(lines)+'\n');return s
