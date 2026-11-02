"""Independent previous-occurrence recount and separate graph/tally reducer."""
from short_rule_map932_common import *
from short_rule_map932_physical import rebuild_key,physical_encrypt
import gzip
COLS=['i','j','s','t','u','v','d','n','rich','literal']
class IndependentHit(C.Structure):
 _fields_=[(k,C.c_int)for k in COLS]+[('mapping',C.c_int*83)]
class IndependentCounter:
 def __init__(self):
  self.lib=C.CDLL(str(G/'independent.dylib'));self.lib.recount932.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_int]
 def count(self,ct,selfmode):
  a=(C.c_int*1027)(*sum(ct,[]));out=(IndependentHit*4096)();n=self.lib.recount932(a,int(selfmode),out,4096);assert n>=0
  return [{k:int(getattr(row,k))for k in COLS}for row in out[:n]]
def signature(hits):return sorted(tuple(h[k]for k in COLS)for h in hits)
def pattern(xs):
 last={};result=[]
 for j,x in enumerate(xs):result.append(j-last[x]if x in last else 0);last[x]=j
 return result
def graph(hits):
 adjacency=collections.defaultdict(set);spans=collections.defaultdict(list)
 for h in hits:
  spans[(h['i'],h['j'],h['u']-h['s'])].append((h['s'],h['t']))
  for k in range(h['t']-h['s']):
   x=(h['i'],h['s']+k);y=(h['j'],h['u']+k);adjacency[x].add(y);adjacency[y].add(x)
 merged=0
 for values in spans.values():
  current=None
  for interval in sorted(values):
   if current is None or interval[0]>=current[1]:merged+=1;current=interval
   else:current=(current[0],max(current[1],interval[1]))
 unseen=set(adjacency);sizes=[];bodysets=[]
 while unseen:
  stack=[unseen.pop()];members=set(stack)
  while stack:
   for v in adjacency[stack.pop()]:
    if v not in members:members.add(v);unseen.discard(v);stack.append(v)
  if len(members)>1:sizes.append(len(members));bodysets.append({v[0]for v in members})
 Rn=sum(sizes);Jn=len(sizes);largest=max(sizes,default=1);unused=9-len(set().union(*bodysets))if bodysets else 9;conf=all(b<={0,1,2}or b<={4,6,7,8}for b in bodysets)
 return dict(M=merged,R=Rn,J=Jn,largest=largest,unused=unused,confined=conf,MAPW=merged>=12 and Rn in range(327,400)and Jn in range(100,123)and largest<=5 and unused>=2 and conf)
def target(hits,where,n=None):
 start=where['start'];end=start+(where['length']if n is None else n)
 for h in hits:
  if h['i']!=where['i']or h['j']!=where['j']or h['u']-h['s']!=where['offset']or h['n']<25 or h['d']==0:continue
  if min(end,h['t'])-max(start,h['s'])>=25:return True
 return False
def summarize(row,hits,selfhits):
 ct=row['ciphertext'];pt=row['plaintext'];q=[h for h in hits if h['n']>=25 and h['d']!=0];same=[h for h in selfhits if h['n']>=25];eq=0
 for h in q:
  assert pattern(ct[h['i']][h['s']:h['t']])==pattern(ct[h['j']][h['u']:h['v']])
  eq+=pt[h['i']][h['s']:h['t']]==pt[h['j']][h['u']:h['v']]
 out=dict(raw_hits=len(hits),qualifying=len(q),self_qualifying=len(same),equal_plaintext_hits=eq,different_plaintext_hits=len(q)-eq,lengths={str(k):v for k,v in collections.Counter(h['n']for h in q).items()},target_flags=[target(hits,h)for h in form()['passages']],same_body_flags=[target(selfhits,h)for h in form()['same_body']],adjacent_doubles=sum(x==y for body in ct for x,y in zip(body[1:],body)),**graph(hits))
 if row['probe']is not None:
  p=row['probe'];out['probe_discovered']=target(selfhits if p['i']==p['j']else hits,p,30);out['guaranteed_tail']=pattern(ct[p['i']][p['start']+3:p['start']+30])==pattern(ct[p['j']][p['other_start']+3:p['other_start']+30])
 if row['arm']=='JOINT_PAD':out['exact_relations']=[pattern(ct[h['i']][h['start']:h['end']])==pattern(ct[h['j']][h['other_start']:h['other_end']])for h in form()['passages']]
 return out
def run():
 clock('stage4_before');t=time.monotonic();counter=IndependentCounter();stages={};grandhits=0;positive_keys=0;positive_bodies=0
 for stage in ['pilot','main']:
  path=G/f'{stage}_packets.jsonl.gz';old=read(R/('PILOT.json'if stage=='pilot'else'SCREEN.json'));assert sha(path)==old['packet_sha256'];acc=collections.defaultdict(list);packets=0;hits_total=0
  with gzip.open(path,'rt')as f:
   for line in f:
    assert used()+time.monotonic()-t<2600,'STAGE4_NUMERICAL_CAP'
    row=json.loads(line);hits=counter.count(row['ciphertext'],False);selfhits=counter.count(row['ciphertext'],True)
    assert signature(hits)==signature(row['hits']),('CROSS_COUNTER',stage,row['rule'],row['A'],row['index'],row['arm'])
    assert signature(selfhits)==signature(row['self_hits']),('SELF_COUNTER',stage,row['rule'],row['A'],row['index'],row['arm'])
    s=summarize(row,hits,selfhits);assert s==row['summary'],('SUMMARY',stage,row['rule'],row['A'],row['arm'])
    if row['arm']=='FRESH':
     base=932100000 if stage=='pilot'else 932200000;seed=base+RULES.index(row['rule'])*100000+row['A']*1000+row['index'];key=rebuild_key(params(sample(row['A'],seed),row['rule']))
     assert physical_encrypt(row['plaintext'],key)==row['ciphertext']
     twin=dict(key,deck=[(x+1)%83 for x in key['deck']]);second=physical_encrypt(row['plaintext'],twin)
     assert all(pattern(a)==pattern(b)for a,b in zip(row['ciphertext'],second));positive_keys+=1;positive_bodies+=9
    acc[row['rule'],str(row['A']),row['arm']].append((s,row['probe']));packets+=1;hits_total+=len(hits)+len(selfhits)
  for (rule,A,arm),values in acc.items():
   xs=[v[0]for v in values];ref=old['stats'][rule][A]['arms'][arm];suc=sum(sum(x['target_flags'])for x in xs);lengths=collections.Counter()
   for s in xs:lengths.update(s['lengths'])
   new=dict(packets=len(xs),target_successes=suc,target_trials=18*len(xs),target_rate=suc/(18*len(xs)),qualifying=sum(x['qualifying']for x in xs),different_plaintext_hits=sum(x['different_plaintext_hits']for x in xs),length_histogram=dict(lengths),MAPW_packets=sum(x['MAPW']for x in xs),all18_discovered=sum(all(x['target_flags'])for x in xs),adjacent_doubles=sum(x['adjacent_doubles']for x in xs))
   if arm=='SINGLE30':
    new.update(probe_successes=sum(x['probe_discovered']for x in xs),probe_trials=len(xs),probe_rate=sum(x['probe_discovered']for x in xs)/len(xs),guaranteed_tails=sum(x['guaranteed_tail']for x in xs))
    for selfmode in [False,True]:
     xx=[s for s,p in values if(p['i']==p['j'])==selfmode];new['self'if selfmode else'cross']=dict(successes=sum(s['probe_discovered']for s in xx),trials=len(xx))
   assert new==ref,('AGGREGATE',stage,rule,A,arm)
  stages[stage]=dict(packets=packets,cross_and_self_hits=hits_total,all_hit_endpoints_and_filters_exact=True,all_record_summaries_and_aggregates_exact=True);grandhits+=hits_total;clock('stage4_'+stage+'_complete',packets=packets,hits=hits_total)
 # Recount all Stage3 inputs and physically replay every emitted candidate.
 manifest=read(R/'EQ_INPUT_COMMITMENT.json');seals=read(R/'EQ_SEAL.json');input_checks=0;candidate_checks=0;independent_geometry=[]
 for row in manifest['rows']+manifest['timing']:
  inp=read(G/row['input']);assert sha(G/row['input'])==row['input_sha256'];hits=counter.count(inp['ciphertext'],False);metrics=graph(hits)
  assert metrics['MAPW']and all(target(hits,h)for h in form()['passages']);independent_geometry.append(dict(case=row['case'],metrics=metrics,all18_covered=True));input_checks+=1
 for row in manifest['rows']:
  sr=next(s for s in seals['outputs']if s['case']==row['case']);assert sha(G/sr['output'])==sr['sha256'];out=read(G/sr['output']);inp=read(G/row['input'])
  for mode in ['baseline','early']:
   for h in out[mode]['hits']:
    assert physical_encrypt(h['plaintext'],rebuild_key(params(h['key'],row['rule'])))==inp['ciphertext'];pp=h['plaintext'];equal=all(pp[z['i']][z['start']:z['end']]==pp[z['j']][z['other_start']:z['other_end']]for z in form()['passages']);assert equal==h['equal_plaintext'];candidate_checks+=1
 for row in read(G/'eq/shards.json'):
  inp=read(G/row['input'])
  for h in row['baseline_hits']+row['EQ_hits']:
   assert physical_encrypt(h['plaintext'],rebuild_key(params(h['key'],row['rule'])))==inp['ciphertext'];candidate_checks+=1
 for d in manifest['diagnostics']:
  q=read(G/d['path']);assert sha(G/d['path'])==d['sha256'];assert physical_encrypt(q['plaintext'],rebuild_key(params(q['key'],q['rule'])))==q['ciphertext'];assert all(q['plaintext'][h['i']][h['start']:h['end']]==q['plaintext'][h['j']][h['other_start']:h['other_end']]for h in form()['passages']);candidate_checks+=1
 pins=read(R/'PINS.json');preserved={p:sha(ROOT/p)==h for p,h in pins['files'].items()};assert all(preserved.values())
 result=dict(label='PASS',counter='Independent C++ previous-occurrence distances; no production face-map counter import',reducer='Independent adjacency components and interval-union reducer',stages=stages,total_cross_and_self_hits=grandhits,all_sampled_key_physical_replays=positive_keys,zero_position_offset_relabeled_state_partition_controls=positive_bodies,positive_control_note='Partition isomorph100%; identical reset copies are literal and excluded by the discovery literal-overlap and opening-cut clauses, as frozen in SCREEN.md.',stage3_input_geometry_checks=input_checks,stage3_candidate_and_diagnostic_physical_checks=candidate_checks,stage3_geometry=independent_geometry,historical_source_pins_preserved=len(preserved),seconds=time.monotonic()-t)
 write(R/'RECOUNT.json',result);charge('stage4_independent_recount',time.monotonic()-t);clock('stage4_complete',label='PASS',packets=sum(s['packets']for s in stages.values()))
if __name__=='__main__':run()
