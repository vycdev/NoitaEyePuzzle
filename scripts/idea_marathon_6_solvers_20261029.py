"""Six finite exact synthetic action experiments; no Eye inputs or language model."""
import sys,os
sys.dont_write_bytecode=True
from idea_marathon_6_20261029 import ROOT,OUT,GEN,ENV,put,read,pin,clock,verify
import itertools,json,random,subprocess,time,math
from cycle3_propagation_run_20261029 import physical,legal,packet_file,actions
from ortools.sat.python import cp_model

def descriptors(n):return [(0,[0,0,0])]+[(1,[x,y,z]) for x in range(n) for y in range(x+1,n) for z in range(x+1,n) if y!=z]
def domains(n,reads):
 out=[]
 for a in range(len(reads)):
  domain=[]
  for kind,tri in descriptors(n):
   perm=list(range(n))
   if kind:
    for x,y in zip(tri,tri[1:]+tri[:1]):perm[x]=y
   perm=[(x+1)%n for x in perm]
   if all(perm[p]!=reads[a] for p in reads):domain.append(dict(kind=kind,tri=tri,perm=perm,inverse=[perm.index(x) for x in range(n)]))
  out.append(domain)
 return out
def origin_paths(packet,choice):
 n=packet['n'];paths=[]
 for text in packet['known']:
  d=list(range(n));orig=[]
  for a in text:orig.append(d[packet['reads'][a]]);d=[d[x] for x in choice[a]['perm']]
  paths.append(orig)
 return paths
def binding(packet,paths,reverse=False):
 labels={};origins={};probes=0
 triples=[(o,c) for path,ct in zip(paths,packet['ciphertext']) for o,c in zip(path,ct)]
 if reverse:triples.reverse()
 for o,c in triples:
  probes+=1
  if labels.get(o,c)!=c or origins.get(c,o)!=o:return None,probes
  labels[o]=c;origins[c]=o
 free=iter(c for c in range(packet['n']) if c not in origins)
 return [labels[p] if p in labels else next(free) for p in range(packet['n'])],probes
def make_key(packet,choice,deck):return dict(deck=deck,read=packet['reads'],kind=[q['kind'] for q in choice],triples=[q['tri'] for q in choice])
def oracle(packet,domain):
 # Independent card-position interpreter, not origin_paths/binding.
 probes=0
 for choice in itertools.product(*domain):
  slots={};labels={};ok=True
  for pt,ct in zip(packet['known'],packet['ciphertext']):
   positions=list(range(packet['n']))
   for a,c in zip(pt,ct):
    # positions maps initial slot to current physical position.
    origin=positions.index(packet['reads'][a]);probes+=1
    if slots.get(origin,c)!=c or labels.get(c,origin)!=origin:ok=False;break
    slots[origin]=c;labels[c]=origin;positions=[choice[a]['inverse'][x] for x in positions]
   if not ok:break
  if ok:return True,probes
 return False,probes
def enumerate_solver(packet,domain,variant):
 t0=time.monotonic();nodes=probes=bindings=class_checks=0;seen={};key=None
 if variant=='S01':
  # Exact finite precursor of first-use effect classes: condition on each other
  # action, retain every physical cycle tuple producing the same observed paths
  # across all bodies. No class representative is asserted equal off these paths.
  groups={}
  for choice in itertools.product(*domain):
   probes+=1;paths=origin_paths(packet,choice);sig=tuple(itertools.chain.from_iterable(paths))
   groups.setdefault(sig,[]).append(choice)
  for sig,members in groups.items():
   nodes+=1;class_checks+=1;choice=members[0];paths=origin_paths(packet,choice)
   deck,b=binding(packet,paths);bindings+=b
   if deck is not None:key=make_key(packet,choice,deck);break
  return dict(status='SAT' if key else 'UNSAT',key=key,nodes=nodes,action_tuple_or_menu_probes=probes,path_binding_probes=bindings,classes_tested=class_checks,total_classes=len(groups),total_members=sum(map(len,groups.values())),largest_class=max(map(len,groups.values()),default=0),seconds=time.monotonic()-t0)
 if variant=='S06':
  filtered=[]
  for a,dd in enumerate(domain):
   keep=[]
   for action in dd:
    probes+=1;paths=[];cc=[]
    for pt,ct in zip(packet['known'],packet['ciphertext']):
     p=packet['reads'][a];path=[];cs=[]
     for v,c in zip(pt,ct):
      if v!=a:break
      path.append(p);cs.append(c);p=action['perm'][p]
     paths.append(path);cc.append(cs)
    temp={**packet,'ciphertext':cc};deck,b=binding(temp,paths);bindings+=b
    if deck is not None:keep.append(action)
   filtered.append(keep)
  domain=filtered
 for choice in itertools.product(*domain):
  probes+=1;nodes+=1;paths=origin_paths(packet,choice);sig=tuple(itertools.chain.from_iterable(paths))
  if variant in ['S01','S04']:
   if sig in seen:continue
   seen[sig]=True;class_checks+=1
  if variant=='S03':
   valid=True
   for i,path in enumerate(paths):
    temp={**packet,'ciphertext':[packet['ciphertext'][i]]};deck,b=binding(temp,[path]);bindings+=b
    if deck is None:valid=False;break
   if not valid:continue
  deck,b=binding(packet,paths,reverse=variant=='S05');bindings+=b
  if deck is not None:key=make_key(packet,choice,deck);break
 return dict(status='SAT' if key else 'UNSAT',key=key,nodes=nodes,action_tuple_or_menu_probes=probes,path_binding_probes=bindings,classes_tested=class_checks,seconds=time.monotonic()-t0)
def cpsat(packet,domain):
 t0=time.monotonic();n=packet['n'];m=cp_model.CpModel();initial=[m.new_int_var(0,n-1,'initial_'+str(c)) for c in range(n)];m.add_all_different(initial)
 av=[m.new_int_var(0,len(d)-1,'action_'+str(a)) for a,d in enumerate(domain)]
 tables=[[(i,p,q['inverse'][p]) for i,q in enumerate(d) for p in range(n)] for d in domain]
 for b,(text,ct) in enumerate(zip(packet['known'],packet['ciphertext'])):
  positions=initial
  for t,(a,c) in enumerate(zip(text,ct)):
   m.add(positions[c]==packet['reads'][a]);after=[m.new_int_var(0,n-1,f'p_{b}_{t}_{c}') for c in range(n)]
   for c in range(n):m.add_allowed_assignments([av[a],positions[c],after[c]],tables[a])
   positions=after
 m.add_decision_strategy(av,cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE)
 s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=20;s.parameters.random_seed=202610290657%2147483647;s.parameters.cp_model_presolve=True
 status=s.solve(m);key=None
 if status in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
  deck=[0]*n
  for c in range(n):deck[s.value(initial[c])]=c
  key=make_key(packet,[d[s.value(v)] for d,v in zip(domain,av)],deck)
 return dict(status='SAT' if key else 'UNSAT' if status==cp_model.INFEASIBLE else 'UNKNOWN',key=key,nodes=int(s.num_branches),cp_conflicts=int(s.num_conflicts),action_tuple_or_menu_probes=None,path_binding_probes=None,table_rows=sum(map(len,tables)),seconds=time.monotonic()-t0),s.response_stats()
def run():
 verify();start=clock('4 before TrackS exact finite screens');rng=random.Random(202610290657);rows=[];packets=[]
 cp=subprocess.run(['clang++','-O3','-std=c++17','scripts/cycle3_r1r2_solver_20261029.cpp','-o',str(GEN/'build/baseline')],env=ENV,text=True,capture_output=True);assert cp.returncode==0,cp.stderr
 for case in range(32):
  assert clock('4 tiny case '+str(case))['awake_seconds']-start['awake_seconds']<2400
  n=5 if case<24 else 7;reads=[0,2];dd=domains(n,reads);choice=[rng.choice(d) for d in dd];plant=make_key(dict(n=n,reads=reads),choice,rng.sample(range(n),n));pt=[[rng.randrange(2) for _ in range(9)] for _ in range(3)];ct=[physical(plant,p) for p in pt]
  if case%3==0:ct[2][rng.randrange(9)]=rng.randrange(n)
  if case in [22,30]:pt[2]=pt[0][:];ct[2]=ct[0][:];ct[2][0]=(ct[2][0]+1)%n
  packet=dict(n=n,A=2,reads=reads,known=pt,ciphertext=ct);sat,op=oracle(packet,dd);packets.append(packet)
  for order in ['default','V1']:
   ip=GEN/'solver'/f'{case}_{order}.txt';out=ip.with_suffix('.json');packet_file(packet,ip,10,reads=reads,n=n)
   p=subprocess.run([str(GEN/'build/baseline'),str(ip),str(out),order],env=ENV,capture_output=True,text=True,timeout=12);assert p.returncode==0,p.stderr
   result=json.loads(out.read_text());assert result['status']==('SAT' if sat else 'UNSAT'),(case,order,result)
   if sat:legal(result['key']);assert [physical(result['key'],p) for p in pt]==ct
   rows.append(dict(case=case,n=n,idea=order,oracle_sat=sat,exact=True,**{k:v for k,v in result.items() if k!='key'}))
  for ident in ['S01','S02','S03','S04','S05','S06']:
   if ident=='S02':result,log=cpsat(packet,dd);(GEN/'logs'/f'cp_{case}.log').write_text(log)
   else:result=enumerate_solver(packet,dd,ident)
   assert result['status']==('SAT' if sat else 'UNSAT'),(case,ident,result)
   if sat:legal(result['key']);assert [physical(result['key'],p) for p in pt]==ct
   (GEN/'solver'/f'{case}_{ident}.json').write_text(json.dumps(result)+'\n')
   rows.append(dict(case=case,n=n,idea=ident,oracle_sat=sat,oracle_binding_probes=op,exact=True,**{k:v for k,v in result.items() if k!='key'}))
  if case%4==0:print(json.dumps(dict(case=case,oracle=sat,elapsed_s=clock('4 progress')['awake_seconds']-start['awake_seconds'])),flush=True)
 (GEN/'solver/packets.json').write_text(json.dumps(packets)+'\n');put('SOLVER_ROWS.json',rows)
 summary=[];base={o:[r for r in rows if r['idea']==o] for o in ['default','V1']}
 for ident in ['S01','S02','S03','S04','S05','S06']:
  rr=[r for r in rows if r['idea']==ident];nodes=sum(r['nodes'] for r in rr);probes=sum(r['action_tuple_or_menu_probes'] or 0 for r in rr);bindings=sum(r['path_binding_probes'] or 0 for r in rr)
  ratios={o:sum(q['nodes'] for q in v)/max(1,nodes) for o,v in base.items()}
  # CP branch decisions, native chronological event nodes, and enumerated complete
  # tuples are explicitly different work units. None is represented as a measured
  # speedup. Only S01/4 are complete effect quotients; construction is charged.
  probe_ratios={o:sum(q['branches']+q.get('candidate_tests',0) for q in v)/max(1,probes) for o,v in base.items()} if ident!='S02' else None
  gate=bool(ident!='S02' and min(probe_ratios.values())>=100)
  summary.append(dict(id=ident,exact=len(rr),n=32,sat=sum(q['oracle_sat'] for q in rr),unsat=sum(not q['oracle_sat'] for q in rr),nodes=nodes,action_tuple_or_menu_probes=probes if ident!='S02' else None,path_binding_probes=bindings if ident!='S02' else None,node_ratio_descriptive=ratios,action_probe_ratio=probe_ratios,r1_eligible=gate,seconds=sum(q['seconds'] for q in rr),qualification='CP internal branches are not equivalent to native event nodes; no full-size release from that ratio alone. Complete tuple/menu constructions are charged for explicit enumeration.'))
 put('SOLVERS.json',dict(rows=summary,baseline={o:dict(nodes=sum(r['nodes'] for r in v),branches=sum(r['branches'] for r in v),candidate_tests=sum(r.get('candidate_tests',0) for r in v),seconds=sum(r['seconds'] for r in v)) for o,v in base.items()},oracle_packets=32,finite_checks=len(rows),all_exact=True,physical_witnesses=sum(r['oracle_sat'] for r in rows),r1_eligible=[q['id'] for q in summary if q['r1_eligible']],checkpoint=clock('4 TrackS checkpoint')))
 print(json.dumps(read('SOLVERS.json'),indent=2))
if __name__=='__main__':run()
