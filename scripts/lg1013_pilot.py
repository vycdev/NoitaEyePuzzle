import sys;sys.dont_write_bytecode=True
"""Four new bilingual plants, three serial300-second calls each, then sealed grading."""
from lg1013_run import *
import array

def setup_source():
 # Copy only the public source generator; redirect every path/import to1013.
 s=(ROOT/'scripts/fn1004_sourceplant.py').read_text().replace('from fn1004_common import *','from lg1013_common import *\n'+r'''
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
def validate_framing(x):
 assert list(map(len,x))==L
 for i,j,n in TREE:assert x[i][:n]==x[j][:n]and x[i][n]!=x[j][n],(i,j,n)
''')
 p=ROOT/'scripts/lg1013_sourceplant.py';p.write_text(s);return load_module(p,'source1013')

def generate():
 clock('stage2_generate_begin');source=setup_source();books=read(R/'SOURCES1013.json')['chosen'];jobs=[]
 write(R/'PILOT_FREEZE1013.json',dict(arms=['995V3','LDS','ANNEAL'],plants=4,alphabets=[27,27,30,30],true_keyword_supplied=True,crib=OPEN,crib_characters=151,cap_seconds=300,maxw=10000,seeds=dict(source='1013021000+i',key='1013022000+i',search='1013023000+10i+arm'),LDS_discrepancy='count of bindings whose chosen candidate has rank>1, ascending bands0..83',ANNEAL='one serial swap chain, fitness6*legal_depth+logp;20k geometric temperature cycle8 to.4;100k restart',pass_rule='Either arm exact planted plaintext in>=2/4, or LDS nodes to exact truth more than10x below995V3. Censored no-truth nodes are lower bounds, not measured nodes-to-truth.',source_freshness='Permitted metadata disjoint; forbidden1011/1012 reservations externally unverified; no gate credit.',model_sha256=sha(R/'MODELS1013.json'),build_sha256=sha(R/'BUILD1013.json'),controls_sha256=sha(R/'CONTROLS1013.json')))
 for i,b in enumerate(books):
  A=b['A'];src=source.packet(f'A{A}',b['book'],1013021000+i);assert source.provenance(src)==1027
  rng=random.Random(1013022000+i);q=list(range(83));rng.shuffle(q);w=[rng.randrange(A),rng.randrange(A),0,0];ct=PHYSICAL.encrypt('M61_A4',w,q,src['plaintext'],A)
  source.validate_framing(ct);assert all(x!=y for c in ct for x,y in zip(c,c[1:]));cr=[p[:n]for p,n in zip(src['plaintext'],OPEN)]
  answer=dict(source=src,text=src['plaintext'],q=q,keyword=w,A=A);write(G/f'answers/pilot{i}.json',answer)
  p=default(ct,cr,A,word=w,cap=300,limit=10000);write(G/f'inputs/pilot_packet{i}.json',p);jobs.append(dict(plant=i,A=A,book=b['book'],path=str(G/f'inputs/pilot_packet{i}.json'),sha256=sha(G/f'inputs/pilot_packet{i}.json')))
 write(R/'PILOT_INPUT_SEAL1013.json',dict(jobs=jobs,answers_excluded_from_solver=True,procedural_not_OS_blind=True))
 clock('stage2_plants_sealed')

def run():
 clock('stage2_pilot_begin');summaries=[]
 for i in range(4):
  for arm in [4,1,2]:
   name=f'pilot_p{i}_a{arm}';p=read(G/f'inputs/pilot_packet{i}.json');p['seed']=1013023000+10*i+arm
   op=G/f'outputs/{name}.jsonl'
   if op.exists():
    summary=next(json.loads(s)for s in(G/'CALLS1013.jsonl').read_text().splitlines()if json.loads(s)['name']==name)
   else:_,summary=solve(name,p,arm)
   summaries.append(summary);write(G/'pilot_progress.json',summaries)
 seal('PILOT_OUTPUT_SEAL1013.json',summaries);clock('stage2_pilot_outputs_sealed')

def scores(A):
 data=array.array('f');data.frombytes((G/f'models/A{A}_order5.bin').read_bytes())
 def score(text):
  total=0
  for row in text:
   for i,a in enumerate(row):
    n=min(i+1,5);ix=0
    for b in row[i-n+1:i+1]:ix=ix*A+b
    total+=data[sum(A**k for k in range(1,n))+ix]
  return total
 return score

def prefix(q,word,ct,A):
 from lg1013_actions import pull,readers
 rs=readers(A);pt=[]
 for c in ct:
  d=list(range(83));row=[]
  for lab in c:
   if q[lab]<0:break
   a=next((a for a in range(A)if d[rs[a]]==q[lab]),None)
   if a is None:break
   row.append(a);d=[d[p]for p in pull('M61_A4',tuple(word),a,A)]
  pt.append(row)
 return pt

def grade():
 clock('stage2_grade_begin');sums=read(G/'pilot_progress.json');assert len(sums)==12;assert(R/'PILOT_OUTPUT_SEAL1013.json').exists();allrows=[];trace_sums=[]
 for i in range(4):
  ans=read(G/f'answers/pilot{i}.json');p=read(G/f'inputs/pilot_packet{i}.json');A=p['a'];score=scores(A);truthlog=score(ans['text'])
  trace=G/f'answers/pilot{i}_trace_q.txt';trace.write_text(' '.join(map(str,ans['q']))+'\n');p['cap']=30
  events,ts=solve(f'trace_p{i}',p,3,trace);trace_sums.append(ts);ranks=[e['rank']for e in events if e['type']=='trace']
  assert any(verify(w,p)==ans['text']for w in events if w['type']=='witness')
  for s in [x for x in sums if x['name'].startswith(f'pilot_p{i}_')]:
   rows=[json.loads(z)for z in(G/f'outputs/{s["name"]}.jsonl').read_text().splitlines()][:-1];witnesses=[w for w in rows if w['type']=='witness'];valid=[(w,verify(w,p))for w in witnesses];assert all(t is not None for _,t in valid)
   truth=[w for w,t in valid if t==ans['text']];wrong=[(score(t),w,t)for w,t in valid if t!=ans['text']]
   raw=read(G/f'outputs/{s["name"]}.jsonl')if False else json.loads((G/f'outputs/{s["name"]}.jsonl').read_text().splitlines()[-1])
   partial=prefix(raw['best_q'],ans['keyword'],p['ct'],A)if 'best_q'in raw else None
   if partial is not None:
    same=[t[:len(b)]for t,b in zip(ans['text'],partial)];sharedtruth=score(same);partialscore=score(partial);depth=sum(map(len,partial))
   else:sharedtruth=partialscore=depth=None
   allrows.append(dict(plant=i,A=A,book=ans['source']['book'],arm=s['arm'],status=s['status'],keys=s['keys'],truth_found=bool(truth),nodes=s['nodes'],cp_branches=s.get('cp_branches'),cp_conflicts=s.get('cp_conflicts'),lazy_cuts=s.get('lazy_cuts'),evaluations=s.get('evaluations'),nodes_to_truth=min((w.get('nodes_at_emit',s['nodes'])for w in truth),default=None),evaluations_to_truth=min((w.get('evaluations_at_emit',0)for w in truth),default=None)if s['arm']==2 else None,completed_discrepancy_budget=s.get('completed_discrepancy_budget'),active_discrepancy_budget=s.get('active_discrepancy_budget'),truth_discrepancies=sum(r>1 for r in ranks),truth_rank_sum=sum(r-1 for r in ranks),truth_binding_ranks=ranks,truth_logp=truthlog,best_wrong_complete_logp=max((x[0]for x in wrong),default=None),best_prefix_depth=depth,best_prefix_logp=partialscore,truth_logp_on_same_prefixes=sharedtruth,best_prefix_mean_logp=partialscore/depth if depth else None,truth_mean_logp=truthlog/1027,cap=s['cap'],seconds=s['wall_seconds']))
 counts={str(arm):sum(r['truth_found']for r in allrows if r['arm']==arm)for arm in [1,2,4]};ratios=[]
 for i in range(4):
  b=next(r for r in allrows if r['plant']==i and r['arm']==4);l=next(r for r in allrows if r['plant']==i and r['arm']==1)
  ratios.append(dict(plant=i,ratio=b['nodes_to_truth']/l['nodes_to_truth']if b['nodes_to_truth']and l['nodes_to_truth']else None,censored=b['nodes_to_truth']is None or l['nodes_to_truth']is None))
 passed=[arm for arm in [1,2]if counts[str(arm)]>=2]
 if any(x['ratio']is not None and x['ratio']>10 for x in ratios)and 1 not in passed:passed.append(1)
 write(R/'PILOT1013.json',dict(rows=allrows,truth_counts=counts,node_ratios=ratios,passing_arms=passed,pilot_label='PASS'if passed else'POWERLESS',full_required_freshness=('SOURCE_IDS_RELEASED_AND_PUBLIC_HASHES_REBUILT'if(R/'RESERVATION_RESOLUTION1013.json').exists()else'BLOCKED_FORBIDDEN_RESERVATIONS'),gates_authorized=False))
 seal('TRACE_OUTPUT_SEAL1013.json',trace_sums);clock('stage2_complete',truth_counts=counts,passing_arms=passed)
if __name__=='__main__':
 {'generate':generate,'run':run,'grade':grade}[sys.argv[1]]()
