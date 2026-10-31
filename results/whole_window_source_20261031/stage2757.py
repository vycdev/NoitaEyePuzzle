import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *

def wholecheck(s):
 seen=set()
 for q in s['plan']['windows']:
  assert q['length']>=2 and len(q['tokens'])==q['length']
  for i,t in zip(q['members'],q['starts']):
   assert t>OPEN[i] and t+q['length']<=L[i]
   for k in range(q['length']):
    assert (i,t+k) not in seen;seen.add((i,t+k))
    assert s['pt'][i][t+k]==q['tokens'][k] and s['provenance'][i][t+k]==q['provenance'][k]
 assert sum(q['length']*len(q['members'])*(len(q['members'])-1)//2 for q in s['plan']['windows'] if q['kind']=='same_clock')==s['plan']['dials']['B0']
 assert s['plan']['retained_inherited_postfork_coordinates']==0
 return len(seen)

def freeze():
 settings=[]
 for shape in ('WHOLE_WINDOW_BUDGET','SEGMENT_RECENSION'):
  for length,copies in [(28,[3,3,3,4]),(36,[3,3,4])]:
   for B in (140,210,280):
    h=4 if shape=='WHOLE_WINDOW_BUDGET' else 8;S=len(copies);J=S*length;R=sum(copies)*length
    w=[max(0,min(b,32)-max(a,h))/(32-h) for a,b in BINS]
    settings.append(dict(id=('WW' if shape=='WHOLE_WINDOW_BUDGET' else 'SR')+f'_L{length}_B{B}',shape=shape,S=S,L=length,copies=copies,B0=B,h=h,d=3 if shape=='SEGMENT_RECENSION' else None,boundary_shift_probability=.125 if shape=='SEGMENT_RECENSION' else 0,internal_repeat_probability=0,prediction=dict(R=R,J=J,M=R-J,class_histogram=dict(collections.Counter({str(c):copies.count(c)*length for c in set(copies)})),rigid_runs=S,same_clock_bins=[round(B*x,6) for x in w],cipher_same_clock_bins=[round(B*x/5+36*(b-a)/83,6) for (a,b),x in zip(BINS,w)],arithmetic='Quote J=S*L, R=L*sum(c), M=R-J; disjoint quote classes each multiplicity c. Same-clock B0 allocated uniformly in lag(h+1..32) approximation; cipher retention1/5 from exposed750, plus iid1/83. No prediction miss kills. Short same-clock windows may coalesce; incidental fringes measured.',inherited_baseline='Exposed baseline R313-332/J58-61; all post-protected inherited coordinates replaced before new reservations are filled, retained inherited provenance contribution0. Literal inherited coincidences remain measured.')))
 save('SETTINGS.json',dict(post_hoc=True,settings=settings,algorithm='laws757.cjs. Reserve quotation occurrences without overlap first. Quotation starts are at least33 clocks after each body maximum protected opening; this leaves early return capacity. WW draws independent uniform late-tail starts and uniform distinct bodies. SR chooses a public opening subtree supporting c, uniform c leaves, anchor and independent offsets -3..3; rare single-letter boundary shift moves the whole next window. Never insert inside a reserved segment. No internal repeats in this menu. Reject infeasible whole plans up to20000. Then enumerate disjoint public-subtree partitions on even-clock two-character tiles after h and within lag32 for every pair. Exact budget DP chooses a seeded feasible path totaling B0 pair-sites, with a seeded representative per attainable tile cost. Fill other positions with private public-book words; reserved quotations are contiguous public-book windows at word starts. Each donor coordinate used by only one plan or private site. Protected openings, lengths and first forks from unchanged745 TB3/A+BE3. Same-clock groups use public tree only; exact Eye mask report-only.',nearest_prior=['745 WHOLE_WINDOW_BUDGET recommendation and PAIR_RETURN','743 RECORD_SLOTS/VERSE_RUBATO','IM21-MOVE8 indels/refrains on older cards'],novelty='This is a conditional source construction, not independent Eye evidence. All laws,dials,rigid-run counter,15% shape window and target values are exposed/posthoc.'))
 save('PROTOCOL.json',dict(namespace=757000000,stages_seconds=[1200,1500,1800,1500,1500,1800,2400],delivery_reserve=1500,frontier_n=64,pilot_n=256,pilot_nulls=64,main_n=2048,main_nulls=1024,shrink=['one cell','1024','512'],rank=['descending CM','descending C5','ascending abs(medianR-363)+abs(medianJ-111)','setting order'],eligibility='45<=medianS2<=95; paired medianJ gain>10 against same-machine baseline; no lower-tail R/M overshoot kill',curve_order=['FRONTIER_REACHES_T','TRADE_IN_SOURCE','MIXED'],verdict_order=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE'],power_rates=[.015,.0075],reference_rate=.001,scoreboard='lead only; exact user rule',new_scientific_inputs='synthetic only; no Eye raw read, no cipher/machine/key fit',excluded_steps=[753,756]))
 return settings

def main():
 clock('stage2_before');t0=time.time();settings=freeze();ts=balanced(757012000,64);laws=[x['id'] for x in settings];save('source_jobs.json',[dict(trial=t,laws=laws) for t in ts],G)
 node(P/'laws757.cjs',[G/'source_jobs.json',G/'source_audit.jsonl'],G/'source_audit.log',1500)
 by=collections.defaultdict(list);graphs={};bad=collections.Counter();rows=[]
 for s in stream(G/'source_audit.jsonl'):
  if s.get('status')=='ILLEGAL_SOURCE':bad[s['law']]+=1;continue
  wholecheck(s);assert list(map(len,s['pt']))==L
  for i,j in itertools.combinations(range(9),2):assert Counters.lcp(s['pt'][i],s['pt'][j])==fork(i,j)
  m=mapstats(components(s['plaintext_H']),s['plaintext_H']);r=dict(trial=s['trial'],law=s['law'],attempts=s['attempts'],baseline_attempts=s['baseline_attempts'],hash=objsha(s),R=m['R'],J=m['J'],M=m['M'],max_class=max(map(len,components(s['plaintext_H'])),default=0),rigid_runs=m['rigid_run_count'],longest=m['longest_run'],class_histogram=m['class_histogram'],shift_count=s['plan']['shifts'],tie_pair_sites=s['plan']['tie_pair_sites'],whole_windows=len(s['plan']['windows']),same_bins=s['curves']['same_bins']);rows.append(r);by[s['law']].append(r)
 table={}
 for a in laws:
  v=by[a];table[a]=dict(n=len(v),failed_sources=bad[a],legal=len(v)==64 and not bad[a],attempts=sum(r['attempts'] for r in v),acceptance=len(v)/sum(r['attempts'] for r in v) if v else 0,**{f:C.qs([r[f] for r in v]) for f in ('R','J','M','rigid_runs','longest','max_class')})
  table[a]['shape']=bool(v and .85*363<=table[a]['R']['median']<=1.15*363 and .85*111<=table[a]['J']['median']<=1.15*111 and all(r['max_class']<=7 for r in v))
  if table[a]['acceptance']<1/20000:table[a]['legal']=False
 save('SOURCE_AUDIT.json',dict(status='PASS',label='SOURCE_SHAPE' if any(x['shape'] for x in table.values()) else 'NO_SOURCE_SHAPE',table=table,rows=rows,legal_settings=[a for a in laws if table[a]['legal']],no_prediction_miss_kills=True,whole_invariants='all final source values and donor coordinates independently checked in Python; no protected fork changed',attempt_denominator='new source proposal attempts; inherited745 structural resampling separately counted'))
 save('STAGE2_CHECKPOINT.json',dict(status='PASS',seconds=time.time()-t0,limit=1800,source_objects=len(rows),no_cipher_draws=True));clock('stage2_checkpoint')
if __name__=='__main__':main()
