"""Post-seal diagnosis only; no recovered text or population identifiability claim."""
from tw1249_campaign import *
def analyze(engine='old'):
 clock('stage2_begin');lad=read(R/('LADDER_'+engine+'1249.json'));fails=sorted(int(k) for k,v in lad['pilot_grades'].items() if v<2);fails+=sorted(x['k'] for x in lad['full'] if not x['POWERED']);level=min(fails) if fails else 16;rows=[];pairs=[]
 for gp in sorted(R.glob('GRADE_'+engine+'_k'+str(level)+'_*.json')):
  grade=read(gp);cohort=read(R/('INPUTS_'+grade['name']+'.json'));seal=read(R/('SEAL_'+grade['name']+'.json'))
  for case,result in zip(cohort['cases'],seal['rows']):
   if case['type']!='plant':continue
   p=read(ROOT/case['input']['path']);a=read(ROOT/case['answer']['path']);pt=p['crib'];T=a['T'];unknown=read(R/'PROTOCOL1249.json')['unknown_order'][:level];rs=model.banks(83,27);queries=[set() for _ in range(27)];hits=collections.Counter();gaps=collections.defaultdict(list);adj=collections.Counter();allruns=[]
   for b,row in enumerate(pt):
    prev={};run=0
    for t,x in enumerate(row):
     if x in unknown:
      hits[x]+=1
      if x in prev:gaps[x].append(t-prev[x])
      prev[x]=t;run+=1
     else:
      if run:allruns.append(run)
      run=0
     if t and row[t-1] in unknown and x in unknown:adj[row[t-1],x]+=1
     site=rs[x]
     for u in range(t-1,-1,-1):
      letter=row[u];queries[letter].add(site);site=(T[letter][site]+1)%83
    if run:allruns.append(run)
   neighbors={x:[] for x in unknown}
   for rr in pt:
    for t,x in enumerate(rr):
     if x in neighbors:neighbors[x].append({rr[u] for u in (t-1,t+1) if 0<=u<len(rr) and rr[u] in unknown})
   obligate=[]
   for x,y in itertools.combinations(unknown,2):
    if neighbors[x] and neighbors[y] and all(y in v for v in neighbors[x]) and all(x in v for v in neighbors[y]):obligate.append([x,y])
   fold=result.get('progress',{}).get('fold',{}) or {};fixed=fold.get('numeric_action_rows',[None]*27);candidate=fold.get('candidate_action_counts',{});out=read(ROOT/result['output']['path'])
   for x in unknown:
    q=queries[x];facts={i:T[x][i] for i in q}
    from tc1245_fold import complete_facts
    r=complete_facts(83,x,rs,facts)
    conditional_count=r['candidates']
    if conditional_count is None:
     free=set(range(83))-q;m=len(free);target=(rs[x]-1)%83;bad_readers=len((set(rs)&free)-{target}) if target in free else 0
     # All queried rows are identity; count legal actions on free sites exactly.
     conditional_count=1+2*math.comb(m,3)+3*math.comb(m,4)-bad_readers*((m-2)+math.comb(m-2,2))
    rows.append(dict(case=case['tag'],language=case.get('language'),status=out['status'],letter='abcdefghijklmnopqrstuvwxyz '[x],letter_index=x,occurrences=hits[x],planted_route_queried_rows=len(q),conditionally_equivalent_move_count=conditional_count,entailed_numeric_rows_lower_bound=fixed[x],root_candidate_count=candidate.get(str(x)),repeat_gap_median=sorted(gaps[x])[len(gaps[x])//2] if gaps[x] else None,repeat_gap_max=max(gaps[x],default=None)))
   pairs.append(dict(case=case['tag'],adjacent_unknown_pairs=[dict(pair=list(k),letters=''.join('abcdefghijklmnopqrstuvwxyz '[x] for x in k),count=v) for k,v in adj.most_common(6)],obligate_adjacent_unknown_pairs=obligate,max_unbroken_unknown_run=max(allruns,default=0),activated_observations=result.get('progress',{}).get('word_equations'),total_observations=1027,search_seconds=out.get('search_stopped_seconds',out['seconds']),rss=result.get('progress',{}).get('peak_rss_bytes')))
 # A bounded deterministic setup-only replay splits construction from actual totals.
 from tc1245_sat import MatrixWords
 setup=[]
 for c in read(R/('INPUTS_'+engine+'_k'+str(level)+'_pilot.json'))['cases']:
  p=read(ROOT/c['input']['path']);p=dict(p,cap=300);tick=time.monotonic();w=MatrixWords(p,G/'outputs'/('anatomy_'+c['tag']+'.json'));ok=w.setup();elapsed=time.monotonic()-tick;w.s.delete();setup.append(dict(case=c['tag'],setup_replay_seconds=elapsed,setup_success=ok,scope='Separate deterministic setup-only replay, not instrumentation of the original search; total minus replay is only an estimate.'))
 dump('ANATOMY1249',dict(utc=utc(),level=level,rows=rows,coupling=pairs,setup_replay=setup,identifiability_scope='Entailed root numeric rows are a sound lower bound, not a complete proof of all forced rows. Queried rows and one-move completion counts condition on the other planted moves and planted routes; every completion agreeing on these routes is ciphertext-equivalent. Counts>1 certify ambiguity of that move; count1 is conditional, not joint uniqueness.',feature_target='Expose all1027observations simultaneously through time-expanded card-valued deck cells and exact transition equalities, so sparse moved-row choices connect long mixed-letter stretches without waiting for a violated word to be activated.'))
 checkpoint('Stage2 first-wall anatomy')
if __name__=='__main__':analyze()
