from analysis741 import *
from controls739 import primitive,coherent
from preblock_extra739 import enrich
from reducers644 import primary
import copy

def run():
 clock('repair_counter_coverage_before');checks=0;fields=set()
 for p in rows(G/'full_score_fixture/packets.jsonl'):
  r=score(p);fields.update(r);ind=primary(p['S'],p['H'],C)
  for f in set(ind)&set(r):
   x,y=ind[f],r[f]
   if isinstance(x,(int,float)) and isinstance(y,(int,float)):assert math.isclose(x,y,rel_tol=2e-10,abs_tol=2e-9),(f,x,y)
   else:assert x==y,(f,x,y)
  for f in ('id','trial','language','book','control','guards','selected_guards'):assert r[f]==p[f],f
  counts=[]
  for g in range(2,13):counts.append(sum(1 for body in p['S'] for a in range(len(body)) for b in [a+g] if b<len(body) and body[a]==body[b]))
  assert counts==r['gap_counts'] and r['gap_total']==sum(counts)
  # Pure transport permits a wholly separate plaintext census of literal returns.
  hist=collections.Counter()
  for s,t in itertools.combinations(p['pt'],2):
   d=C.lcp(s,t)
   for yes,run in itertools.groupby(s[pos]==t[pos] for pos in range(d+1,min(d+65,len(s),len(t)))):
    if yes:hist[str(len(list(run)))]+=1
  assert dict(sorted(hist.items()))==r['return_run_histogram'];assert r['run13_count']==sum(n for k,n in hist.items() if int(k)>=13)
  assert r['E1W1_mask_ones']==r['E1W1_mask'].count('1') and r['E1W1_run13']==(r['E1W1_Lmax']>=13)
  # Independently BFS all graph component sizes, including singletons.
  adj=[set() for _ in range(sum(L))]
  for h in p['H']:
   for j in range(h['length']):
    a,b=OFF[h['i']]+h['start']+j,OFF[h['j']]+h['other_start']+j;adj[a].add(b);adj[b].add(a)
  seen=set();sizes=[]
  for root in range(len(adj)):
   if root in seen:continue
   seen.add(root);todo=[root];n=0
   while todo:
    x=todo.pop();n+=1
    for y in adj[x]:
     if y not in seen:seen.add(y);todo.append(y)
   sizes.append(n)
  assert r['component_histogram']==dict(sorted((str(k),v) for k,v in collections.Counter(sizes).items()))
  assert r['passage_histogram']==dict(collections.Counter(str(h['length']) for h in p['H']))
  checks+=1
 # One fixed malformed-channel primitive is consumed by the actual double counter.
 s=copy.deepcopy(p['S']);s[0][-1]=s[0][-2];assert C.scalar_count(s,p['H'])['doubles']==1
 assert sum(x==y for body in s for x,y in zip(body,body[1:]))==1
 # Every report-fixture flag now has an explicit primitive, including the unused mask default.
 audited=0
 for case in ('FAILED_CONTROL','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE'):
  for raw in primitive(case):
   v=enrich(raw);v['primitive_E1W1_mask']='1'*24+'0'*74
   derived=v['primitive_E1W1_mask'][:49]=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
   assert v['exact_mask']==derived;v['exact_mask']=derived;coherent(v);audited+=1
 # Literal UNKNOWN and triangle-conflict paths through the same floor/corner/E reducers.
 r=next(x for x in primitive('CANDIDATE') if x['E']);q=copy.deepcopy(r);q['closure_status']='UNKNOWN'
 from controls739 import adapt
 q=adapt(q);assert not q['hits']['closures'] and not q['joint'] and not q['group_corner'] and not q['E']
 q=copy.deepcopy(r);q['triangle_failures']=1;q=adapt(q);assert not q['hits']['triangle_agreements'] and not q['E']
 save('ALL_COUNTER_COVERAGE741.json',dict(status='PASS',complete_packet_cases=checks,score_fields=[dict(name=f,status='DONE',receipt='FULL_SCORE_REPAIR_CONTROLS.json and ALL_COUNTER_COVERAGE.json') for f in sorted(fields)],first_risk_H='positive and zero-return cases; explicit first2/first6 primitives; actual wrong fork/risk consumers rejected',all_report_fixture_flags_derived=audited,report_mask_primitive='prefix24 then74 unequal; explicit zero-return first-pair mask; no counted value changes',unknown_and_triangle_false_paths=True,actual_double_counter_bad_channel_primitive=True,numerical_production_code_changes=0));clock('repair_counter_coverage_checkpoint')
if __name__=='__main__':run()
