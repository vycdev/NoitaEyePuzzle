import copy,json,hashlib,itertools,time
from audit import Builder,actions,direct,inverse,allkeys,dump,P,G
from pysat.solvers import Cadical195
n=4;A=2;words=[[0,1],[1,0]];keys=allkeys(n,A);deck,acts=keys[0];cipher=direct(n,words,deck,acts)
assert cipher==inverse(n,words,deck,acts)
# Every legal key is replayed independently, covering all cycle orientations and reset.
for d,a in keys:assert direct(n,words,d,a)==inverse(n,words,d,a)
for arm in (False,True):
 b=Builder(n,A,words,cipher,arm);model=b.extend(deck,acts);assert b.verify(model)
 # Free Boolean auxiliary doubles assignments but complete-key block removes both.
 with Cadical195(bootstrap_with=b.cl) as s:
  free=len(b.rev);s.add_clause([free,-free]); assert s.solve(assumptions=[free]);assert s.solve(assumptions=[-free]);s.add_clause(b.block((deck,acts)));assert not s.solve(assumptions=[b.deck[c][deck.index(c)] for c in range(n)]+[b.choice[a][b.lists[a].index(acts[a])] for a in range(A)])
# Check the canonical extension on every complete legal key, including alternatives.
for d,a in keys:
 c=direct(n,words,d,a)
 for arm in (False,True):
  tmp=Builder(n,A,words,c,arm);assert tmp.verify(tmp.extend(d,a))
# Serialize, rehash and independently validate corrupted objects.
b=Builder(n,A,words,cipher,True);model=b.extend(deck,acts)
def check(record):
 try:
  assert record['status']=='SAT'
  d=tuple(record['deck']);a=tuple(tuple(x) for x in record['actions']);assert (d,a) in keys
  assert direct(n,words,d,a)==cipher
  asserted=set(record['positive']);assert asserted==b.extend(d,a) and b.verify(asserted)
  assert record['clauses']==[list(c) for c in b.cl]
  assert record['block']==list(b.block((d,a)))
  assert record['count']==1 and record['prose']=='one verified complete key'
  return True
 except (AssertionError,ValueError,IndexError,KeyError,TypeError):return False
base={'status':'SAT','deck':list(deck),'actions':[list(t) for t in acts],'positive':sorted(model),'clauses':[list(c) for c in b.cl],'block':list(b.block((deck,acts))),'count':1,'prose':'one verified complete key'}
assert check(base)
mutants={}
for fault in ('clause','selector','hit','trajectory','deck','action','block','count','prose','status','missing_clause'):
 x=copy.deepcopy(base)
 if fault=='clause':x['clauses'][0].append(999999)
 if fault in ('selector','hit','trajectory'):
  tag={'selector':'s','hit':'h','trajectory':'p'}[fault];v=next(v for k,v in b.names.items() if k[0]==tag);x['positive'] = sorted(set(x['positive'])^{v})
 if fault=='deck':x['deck'][0]=x['deck'][1]
 if fault=='action':x['actions'][0][0]=n
 if fault=='block':x['block'].pop()
 if fault=='count':x['count']=2
 if fault=='prose':x['prose']='two verified complete keys'
 if fault=='status':x['status']='UNKNOWN'
 if fault=='missing_clause':
  body,face,tick,act,prev,nxt,hits=b.trans[0];selector=b.select[act][0][0];source=prev[1]
  x['clauses'].remove([-selector,source,-hits[0]])
 raw=json.dumps(x,sort_keys=True).encode();path=G/('fault_'+fault+'.json');path.write_bytes(raw);rehash=hashlib.sha256(path.read_bytes()).hexdigest();decoded=json.loads(path.read_bytes());mutants[fault]={'sha256':rehash,'rejected':not check(decoded)}
assert all(v['rejected'] for v in mutants.values())
# Conflict budget on a genuinely nontrivial SAT instance gives an actual limited UNKNOWN.
holes=7; pigeons=8
clauses=[[i*holes+j+1 for j in range(holes)] for i in range(pigeons)]
clauses += [[-(i*holes+h+1),-(j*holes+h+1)] for h in range(holes) for i in range(pigeons) for j in range(i+1,pigeons)]
with Cadical195(bootstrap_with=clauses) as s:
 s.conf_budget(1);limited=s.solve_limited();assert limited is None
# Fresh independent zero fibre and no positive projection.
empty=[[0,0],[0,0]]
for arm in (False,True):assert Builder(n,A,words,empty,arm).enumerate()==set()
dump(P/'CONTROLS.json',{'legal_keys_direct_vs_inverse':len(keys),'free_auxiliary':True,'supplied_complete_key_extensions_per_arm':len(keys),'zero_fibre':True,'real_conflict_cap':'UNKNOWN','rehash_faults':mutants,'missing_clause_interpretation':'formula reconstruction rejects it; no projected-key counterexample asserted','timing':'executed before follow-up freeze'})

# Parse and audit a complete signed assignment, including malformed vectors.
def signed_check(values):
 if len(values)!=len(b.rev)-1 or {abs(v) for v in values}!=set(range(1,len(b.rev))):return False
 return b.verify({v for v in values if v>0})
signed=[i if i in model else -i for i in range(1,len(b.rev))]
assert signed_check(signed) and not signed_check(signed[:-1]) and not signed_check(signed+[signed[0]])
assert not signed_check([(-v if abs(v)==next(iter(model)) else v) for v in signed])
for status in ('UNKNOWN','UNSAT','UNSAT_UNCERTIFIED','TIMEOUT','ERROR','sat',''):
 bad=copy.deepcopy(base);bad['status']=status;assert not check(json.loads(json.dumps(bad)))
# Independent empty physical-key rebuild of one finite packet.
fresh=Builder(n,A,words,cipher,True);assert fresh.cl==b.cl and fresh.enumerate()==b.enumerate()
obj=json.loads((P/'CONTROLS.json').read_text());obj.update({'signed_assignment_malformed_rejection':True,'malformed_statuses_rejected':7,'empty_packet_rebuild':True});dump(P/'CONTROLS.json',obj)
