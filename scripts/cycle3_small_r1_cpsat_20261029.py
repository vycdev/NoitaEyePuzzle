#!/usr/bin/env python3
"""Step 259: synthetic small-cycle exact CP-SAT feasibility screen."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import datetime as dt, hashlib, itertools, json, random, time, sys
from pathlib import Path
from ortools.sat.python import cp_model
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results/cycle3_small_r1_cpsat_screen_20261029'; GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T19:02:48+00:00'); M0=time.monotonic(); CHARGE=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
def clock(label):
 now=dt.datetime.now(dt.timezone.utc); elapsed=max((now-START).total_seconds(),time.monotonic()-M0+CHARGE)
 row={'stage':label,'utc':now.isoformat(),'awake_seconds':round(elapsed,3)}
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 if elapsed>=10800:raise RuntimeError('hard time limit')
 return row
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p):
 b=p.read_bytes();return {'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def actions(n,reads,a):
 rows=[tuple(range(n))]
 for x,y,z in itertools.combinations(range(n),3):
  for v in ((x,y,z),(x,z,y)):
   q=list(range(n))
   for i in range(3):q[v[i]]=v[(i+1)%3]
   rows.append(tuple(q))
 return [q for q in rows if all((q[r]+1)%n!=reads[a] for r in reads)]
def inv(p):
 q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 return q
def physical(n,reads,deck,acts,words):
 # Scatter cards through the inverse of gather; independent of CP element constraints.
 out=[]
 for word in words:
  position=inv(deck); result=[]
  for a in word:
   result.append(position.index(reads[a])); t=inv(acts[a]);position=[t[(x-1)%n] for x in position]
  out.append(result)
 return out
def check(packet,key):
 n=packet['n'];reads=packet['reads'];deck=key['deck'];act=key['actions']
 if len(deck)!=n or sorted(deck)!=list(range(n)) or len(act)!=len(reads):return False
 if any(tuple(t) not in actions(n,reads,a) for a,t in enumerate(act)):return False
 return physical(n,reads,deck,act,packet['words'])==packet['cipher']
def plant(n,a,seed):
 r=random.Random(seed);reads=[2*i for i in range(a)]; deck=r.sample(range(n),n); acts=[list(r.choice(actions(n,reads,i))) for i in range(a)]
 prefix=[i%a for i in range(8)]; second=[r.randrange(a) for _ in range(8)];words=[]
 for length,k in zip((40,48,56),(16,16,8)):
  base=(prefix+second)[:k];words.append(base+[r.randrange(a) for _ in range(length-k)])
 packet={'n':n,'reads':reads,'shuffle':[(p+1)%n for p in range(n)],'words':words,'cipher':physical(n,reads,deck,acts,words)}
 return packet,{'deck':deck,'actions':acts}
def solve(packet,seconds,key=None):
 start=time.monotonic(); n=packet['n'];reads=packet['reads'];m=cp_model.CpModel(); lists=[actions(n,reads,a) for a in range(len(reads))]
 choice=[m.new_int_var(0,len(rows)-1,f'a{a}') for a,rows in enumerate(lists)]
 initial=[m.new_int_var(0,n-1,f'initial_card_{c}') for c in range(n)];m.add_all_different(initial)
 if key is not None:
  for c,p in enumerate(inv(key['deck'])):m.add(initial[c]==p)
  for a,t in enumerate(key['actions']):m.add(choice[a]==lists[a].index(tuple(t)))
 # Each complete inverse action row maps old position to new position.
 maps=[]
 for a,rows in enumerate(lists):
  inverses=[inv(row) for row in rows]; entries=[]
  for p in range(n):
   v=m.new_int_var(0,n-1,f'map_{a}_{p}');m.add_element(choice[a],[q[(p-1)%n] for q in inverses],v);entries.append(v)
  maps.append(entries)
 for b,(word,cipher) in enumerate(zip(packet['words'],packet['cipher'])):
  pos=initial
  for tick,(a,c) in enumerate(zip(word,cipher)):
   m.add(pos[c]==reads[a]); nxt=[]
   for card in range(n):
    v=m.new_int_var(0,n-1,f'p_{b}_{tick}_{card}');m.add_element(pos[card],maps[a],v);nxt.append(v)
   pos=nxt
 s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=259;s.parameters.max_time_in_seconds=seconds;s.parameters.stop_after_first_solution=True
 build=time.monotonic()-start; status=s.solve(m);name=s.status_name(status);result={'status':name,'build_s':build,'solver_wall_s':s.wall_time,'total_awake_s':time.monotonic()-start,'branches':s.num_branches,'conflicts':s.num_conflicts,'variables':len(m.proto.variables),'constraints':len(m.proto.constraints)}
 if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  pos=[s.value(v) for v in initial];deck=inv(pos);result['key']={'deck':deck,'actions':[list(lists[a][s.value(choice[a])]) for a in range(len(reads))]}
 return result
def finalizer(packet,path):
 try:
  x=json.loads(path.read_text()); st=x['status']
  if st in ('FEASIBLE','OPTIMAL'):
   return 'VALID' if check(packet,x['key']) else 'BAD_WITNESS'
  if st in ('UNKNOWN','INFEASIBLE','MODEL_INVALID'):return st
  return 'BAD_STATUS'
 except (OSError,ValueError,KeyError,TypeError,IndexError):return 'INVALID_FILE'
def writer(p,r):dump(p,r)
def development():
 clock('before exhaustive barrier');n=4;reads=[0,2];ls=[actions(n,reads,a) for a in range(2)]; words=[[0,1],[1,0]]; fibers={}
 for deck in itertools.permutations(range(n)):
  for aa in itertools.product(*ls):
   ct=physical(n,reads,deck,aa,words); t=tuple(sum(ct,[]));fibers.setdefault(t,[]).append((deck,aa))
 results={'legal_actions':[len(x) for x in ls],'keys_enumerated':24*len(ls[0])*len(ls[1]),'fibers':len(fibers),'cases':0,'sat':0,'unsat':0}
 for t in itertools.product(range(n),repeat=4):
  p={'n':n,'reads':reads,'words':words,'cipher':[list(t[:2]),list(t[2:])]};o=solve(p,5); expected=t in fibers
  assert (o['status'] in ('OPTIMAL','FEASIBLE'))==expected,(t,o)
  if expected:assert check(p,o['key']) and (tuple(o['key']['deck']),tuple(map(tuple,o['key']['actions']))) in fibers[t]
  else:assert o['status']=='INFEASIBLE'
  results['cases']+=1;results['sat' if expected else 'unsat']+=1
 alt=next(v for v in fibers.values() if len(v)>1);assert alt[0]!=alt[1];results['alternative_key']=True
 # Noncommuting actions and physical gather cross-checks at N5/6.
 controls=[]
 for n in (5,6):
  rd=[0,2]; ls=[actions(n,rd,a) for a in range(2)]
  pair=next((x,y) for x in ls[0] for y in ls[1] if [x[y[i]] for i in range(n)]!=[y[x[i]] for i in range(n)])
  deck=list(range(n));words=[[0,1,0,1,1,0],[1,0,1,0]];ct=physical(n,rd,deck,pair,words)
  d=deck[:];g=[]
  for a in words[0]:g.append(d[rd[a]]);d=[d[(pair[a][p]+1)%n] for p in range(n)]
  assert g==ct[0];p={'n':n,'reads':rd,'words':words,'cipher':ct};r=solve(p,10);assert check(p,r['key']);controls.append({'n':n,'status':r['status']})
 results['noncommuting']=controls
 # Timing, shuffle, action and reset mutants must differ from the correct output.
 p,k=plant(8,3,259700008);correct=p['cipher']; w=p['words'][0];d=k['deck'][:];timing=[];wrongshuffle=[];wrongaction=[];d2=d[:];d3=d[:]
 for a in w:
  t=k['actions'][a];d=[d[(t[i]+1)%8] for i in range(8)];timing.append(d[p['reads'][a]])
  wrongshuffle.append(d2[p['reads'][a]]);d2=[d2[(t[i]+2)%8] for i in range(8)]
  wrongaction.append(d3[p['reads'][a]]);d3=[d3[(i+1)%8] for i in range(8)]
 assert timing!=correct[0] and wrongshuffle!=correct[0] and wrongaction!=correct[0]
 d=k['deck'][:]
 for a in w:d=[d[(k['actions'][a][i]+1)%8] for i in range(8)]
 assert d[p['reads'][p['words'][1][0]]]!=correct[1][0] or physical(8,p['reads'],d,k['actions'],[p['words'][1]])[0]!=correct[1]
 results['mutants_rejected']=['update timing','shuffle','action','reset']
 # Exercise actual serialization and finalizer, including invalid routes.
 valid=solve(p,60,key=k);assert check(p,valid['key']); f=GEN/'finalizer_test.json';tests={}
 cases={'valid':valid,'unknown':{'status':'UNKNOWN'},'unsat':{'status':'INFEASIBLE'},'invalid_model':{'status':'MODEL_INVALID'},'partial':{'status':'FEASIBLE','key':{'deck':k['deck'],'actions':k['actions'][:-1]}},'bad_permutation':{'status':'FEASIBLE','key':{'deck':[0]*8,'actions':k['actions']}},'corrupted':{'status':'FEASIBLE','key':{'deck':list(reversed(k['deck'])),'actions':k['actions']}}}
 for name,obj in cases.items():writer(f,obj);tests[name]=finalizer(p,f)
 f.write_text('{');tests['truncated']=finalizer(p,f);f.unlink();tests['missing']=finalizer(p,f)
 assert tests=={'valid':'VALID','unknown':'UNKNOWN','unsat':'INFEASIBLE','invalid_model':'MODEL_INVALID','partial':'BAD_WITNESS','bad_permutation':'BAD_WITNESS','corrupted':'BAD_WITNESS','truncated':'INVALID_FILE','missing':'INVALID_FILE'},tests
 results['finalizer']=tests;dump(OUT/'BARRIER.json',results);clock('exhaustive barrier checkpoint')
 return results
def pilot():
 clock('before pilot');rows=[]
 for seed in (259700000,259700001):
  p,k=plant(8,3,seed)
  for mode in ('supplied','unknown'):
   r=solve(p,60,k if mode=='supplied' else None);writer(GEN/f'pilot_{seed}_{mode}.json',r); v=finalizer(p,GEN/f'pilot_{seed}_{mode}.json');rows.append({'seed':seed,'mode':mode,'verification':v,**{x:y for x,y in r.items() if x!='key'}})
 for n,a in ((12,4),(20,6)):
  p,k=plant(n,a,259700010+n);r=solve(p,30,k);writer(GEN/f'scale_{n}.json',r);rows.append({'n':n,'mode':'supplied_scale','verification':finalizer(p,GEN/f'scale_{n}.json'),**{x:y for x,y in r.items() if x!='key'}})
  bad=dict(p);bad['words']=[p['words'][0],p['words'][0]];bad['cipher']=[p['cipher'][0],p['cipher'][0][:]];bad['cipher'][1][0]=(bad['cipher'][1][0]+1)%n
  r=solve(bad,30);rows.append({'n':n,'mode':'contradictory_reset','verification':r['status'],**r})
 passed=all(x['verification'] in ('VALID','INFEASIBLE') and (x['mode']!='contradictory_reset' or x['verification']=='INFEASIBLE') for x in rows)
 dump(OUT/'PILOT.json',{'rows':rows,'pass':passed});clock('pilot checkpoint');return passed
def decode(packet,key):
 result=[];n=packet['n'];reads=packet['reads']
 for ciphertext in packet['cipher']:
  deck=key['deck'][:];word=[]
  for card in ciphertext:
   candidates=[a for a,r in enumerate(reads) if deck[r]==card]
   if len(candidates)!=1:return None
   a=candidates[0];word.append(a);t=key['actions'][a];deck=[deck[(t[p]+1)%n] for p in range(n)]
  result.append(word)
 return result
def main_run():
 clock('before freeze'); assert json.loads((OUT/'PILOT.json').read_text())['pass']
 protocol={'frozen_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'code':digest(Path(__file__)),'model':'one legal complete action choice per letter; all-different initial card positions; shared action maps and explicit card positions at every known tick; reset to initial positions per body; emit first; no symmetry or hint','readers':'2a','shuffle':'p+1 mod N','bank_ejection':'for every a,b, (T_a(r_b)+1) mod N != r_a','source':'Python random.Random(seed); sample(range(N),N) deck; choice uniformly in ordered complete legal action list per letter; prefix i mod A for 8, random shared next 8 for first two, independent random suffixes; lengths 40,48,56; no rejection','seed_cases':[[12,4,259100000],[12,4,259100001],[20,6,259100002],[20,6,259100003]],'solver':{'ortools_version':__import__('ortools').__version__,'workers':1,'seed':259,'max_time_in_seconds':600,'stop_after_first_solution':True,'selection':'first verified SAT witness'},'limits':'10800 awake seconds total; reserve 1200 seconds for delivery; no main run if pilot fails','scope':'synthetic only; known text; no Eye input or recovery-gate credit'}
 dump(OUT/'PROTOCOL.json',protocol);dump(OUT/'PROTOCOL_SEAL.json',digest(OUT/'PROTOCOL.json'));clock('freeze checkpoint')
 specs=protocol['seed_cases'];packets=[]
 for n,a,seed in specs:
  p,k=plant(n,a,seed);packets.append((p,k));dump(GEN/f'packet_{seed}.json',p);dump(GEN/f'answer_{seed}.json',k)
 clock('plants generated checkpoint'); rows=[]
 for (n,a,seed),(p,k) in zip(specs,packets):
  assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()<9600
  clock(f'before case {seed}');r=solve(p,600);path=GEN/f'output_{seed}.json';writer(path,r)
  rows.append({'seed':seed,'output':digest(path),'status':r['status'],'solver_wall_s':r['solver_wall_s'],'total_awake_s':r['total_awake_s'],'build_s':r['build_s'],'branches':r['branches'],'conflicts':r['conflicts'],'variables':r['variables'],'constraints':r['constraints']})
  clock(f'case {seed} checkpoint')
  if r['status']=='INFEASIBLE':break
 dump(OUT/'OUTPUT_SEAL.json',{'rows':rows,'sealed_utc':dt.datetime.now(dt.timezone.utc).isoformat()});clock('output seal checkpoint')
 # All outputs are closed and hashed before reading answers for evaluation.
 audit=[];dest=GEN/'independent_aggregate';dest.mkdir(exist_ok=True)
 for row in rows:
  seed=row['seed'];p=json.loads((GEN/f'packet_{seed}.json').read_text());k=json.loads((GEN/f'answer_{seed}.json').read_text());n=p['n'];a=len(p['reads'])
  pp,kk=plant(n,a,seed);assert p==pp and k==kk and digest(GEN/f'output_{seed}.json')==row['output']
  r=json.loads((GEN/f'output_{seed}.json').read_text());v=finalizer(p,GEN/f'output_{seed}.json');item={'seed':seed,'status':r['status'],'verified':v,'seed_replay':True}
  if v=='VALID':
   q=r['key'];item.update(scatter_reencryption=True,decoder_exact=decode(p,q)==p['words'],exact_key=q==k,exact_actions=sum(x==y for x,y in zip(q['actions'],k['actions'])),used_actions=len(set(sum(p['words'],[]))))
   assert item['decoder_exact']
  audit.append(item)
 dump(dest/'aggregate.json',{'rows':audit});dump(OUT/'AUDIT.json',{'rows':audit,'aggregate_hash':digest(dest/'aggregate.json')});clock('audit checkpoint')
if __name__=='__main__':
 GEN.mkdir(parents=True,exist_ok=True)
 if sys.argv[1:] == ['main']:main_run()
 else:clock('start');development();ok=pilot();print('PILOT',ok,flush=True)
