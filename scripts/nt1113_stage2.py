"""Seal fresh natural-window plants before exact puzzle naming searches."""
from nt1113_sources import *
from nt1113_readability import features,independent_features

def seal():
 clock('stage2_seal_before');assert read(R/'CONTROLS1113.json')['status']=='PASS';pushed(R/'NAMETREE1113.json');prepare_nulls()
 hunt=read(R/'NATURAL_SOURCE_FEASIBILITY1113.json');members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json');rows=[];used=[]
 for case,book in enumerate(PILOT_BOOKS):
  family=['CREVASSE_LADDER','MATRIX_EJECT'][case//2];seed=1113200000+case;m=random.Random(seed).choice([m for m in members if m['family']==family]);mi=['CREVASSE_LADDER_01','CREVASSE_LADDER_00','MATRIX_EJECT_01'].index(m['name']);exact=None
  compatible=[r for r in hunt['rows']if r['book']not in used and any(q[0]==mi for q in r.get('matches',[]))]
  if compatible:
   selected=compatible[0];book=selected['book'];exact=[[q[1],q[2]]for q in selected['matches']if q[0]==mi]
  construction_rejections=[]
  candidates=[book]+[r['book']for r in hunt['rows']if 'error'not in r and r['book']not in used and r['book']not in GATE_BOOKS and r['book']!=book]
  for candidate in candidates:
   try:
    x=natural_windows(m,seed,candidate,exact_pairs=exact if candidate==book else None);book=candidate;break
   except RuntimeError as error:construction_rejections.append(dict(book=candidate,reason=str(error)))
  else:raise RuntimeError(('FRESH_NATURAL_FORK_CONSTRUCTION_EXHAUSTED',case))
  used.append(book)
  inp=G/f'inputs/pilot{case}.json';ans=G/f'answers/pilot{case}.json';write(inp,dict(ciphertext=x['ciphertext']));write(ans,x)
  null,cert=strict_null(x['ciphertext'],1113250000+case);np=G/f'inputs/null{case}.json';cp=G/f'null{case}_certificate.json';write(np,dict(ciphertext=null));write(cp,cert)
  rows.append(dict(case=case,book=book,seed=seed,member=m['name'],family=family,input=pin(inp),answer=pin(ans),null_seed=1113250000+case,null=pin(np),null_certificate=pin(cp),mask49_matches_frozen=x['source']['mask49_matches_frozen'],null_changes=cert['changes'],source_construction_rejections=construction_rejections))
  print('SEALED',case,m['name'],book,'mask',x['source']['mask49_matches_frozen'],flush=True)
 framing=all(r['mask49_matches_frozen']for r in rows)
 write(R/'PILOT_INPUT_SEAL1113.json',dict(status='SEALED_BEFORE_SEARCH',rows=rows,plants_exposed=True,qualifying_framing=framing,qualification='All nine bodies are continuous prose with exact36forks. A natural source mask mismatch is a disclosed framing departure and cannot earn POWERED or authorize Eye access.',search=dict(cap=2000000,probes=2000,language=True,lookahead=True,topk=5),null_policy='Each strict synthetic-parent null searched over all15or16members of its family with identical cap/probes. Preserve actual parent first49 literally, forks, histograms, no doubles, detected spans and borders. No search-result conditioning.',book_policy='First compatible title-approved fresh book in predeclared hunt order; otherwise original book yields diagnostic-only natural framing. Never condition on naming-search or language outcomes.',source_hunt=pin(R/'NATURAL_SOURCE_FEASIBILITY1113.json'),source_law=pin(ROOT/'scripts/nt1113_sources.py'),Eye_reads=0))
 clock('stage2_sealed',qualifying_framing=framing);checkpoint('stage2 seal natural continuous prose plants and strict nulls')

def summary(out,x=None):
 best=out['top'][0]if out['top']else None;correct=sum(a==b for a,b in zip(sum(best['plaintext'],[]),sum(x['plaintext'],[])))if best and x else 0
 card=features(best['plaintext'])if best else None
 all_cards=[features(r['plaintext'])for r in out['top']]
 coverage=out['status']!='CAPPED'and out['complete_leaves']==len(out['top'])
 if card:
  ind=independent_features(best['plaintext']);assert all(abs(card[k]-ind[k])<1e-7 for k in card)
 return dict(status=out['status'],nodes=out['nodes'],complete_leaves=out['complete_leaves'],full_naming_count=out['full_naming_count'],seconds=out['seconds'],probe_seconds=out['probe_seconds'],estimated_nodes=out['estimated_nodes'],estimated_nodes_se=out['estimated_nodes_se'],estimated_leaves=out['estimated_leaves'],estimated_leaves_se=out['estimated_leaves_se'],probe_leaf_hits=out['probe_leaf_hits'],truth_seen=out['truth_seen'],correct=correct,fraction=correct/sum(L),readability=card,readable=bool(card and card['accepted_v3']),all_leaves_readability_checked=coverage,all_legal_namings_unreadable=coverage and not any(v['accepted_v3']for v in all_cards),certified_equivalent=best is not None,accuracy_pass=bool(best and x and correct>=math.ceil(.98*sum(L))),depth_profile=out['depth_profile'],output=out['output'])

def run():
 clock('stage2_pilot_before');pushed(R/'PILOT_INPUT_SEAL1113.json');seal=read(R/'PILOT_INPUT_SEAL1113.json');members=read(ROOT/'results/multicard_1109_20261106/MEMBERS1109.json');rows=[]
 shutil.copy2(ROOT/'generated/nb1112/namebeam',G/'namebeam')
 # The unchanged1112 binary runs only in owned1113 storage; truth is telemetry only.
 for c in seal['rows']:
  x=read(ROOT/c['answer']['path']);m=x['model'];packet=x['ciphertext'];clock('stage2_plant_before',case=c['case'])
  existing=G/f'outputs/pilot{c["case"]}.json'
  if existing.exists():
   out=read(existing);out.update(output=pin(existing),input=pin(G/f'inputs/pilot{c["case"]}.txt'))
  else:out=tree(m,packet,f'pilot{c["case"]}',cap=seal['search']['cap'],probes=2000,truth=inverse(x['naming']),seed=1113260000+c['case'],timeout=1200)
  row=dict(kind='plant',case=c['case'],family=c['family'],member=m['name'],**summary(out,x));row['planted_readability']=features(x['plaintext']);rows.append(row);write(G/'pilot_progress.json',rows)
  bout=beam(m,packet,4096,f'nt1113_comparison{c["case"]}',truth=inverse(x['naming']))
  trace=[json.loads(s)for s in(ROOT/bout['trace']['path']).read_text().splitlines()];row['beam4096']=dict(output=bout['output'],trace=bout['trace'],drop=next((r for r in trace if not r['true_alive']),None),truth_drop_depth=bout['truth_drop_depth'])
  print('PLANT',c['case'],row['status'],row['nodes'],row['complete_leaves'],row['estimated_nodes'],flush=True);write(G/'pilot_progress.json',rows)
 for c in seal['rows']:
  calls=[];packet=read(ROOT/c['null']['path'])['ciphertext'];best=None
  for m in [m for m in members if m['family']==c['family']]:
   elapsed=clock('stage2_null_before',case=c['case'],member=m['name'])
   if elapsed>6400:raise TimeoutError('STAGE2_LIMIT: null calls unfinished at1h50; no power/price authorization')
   out=tree(m,packet,f'null{c["case"]}_{m["name"]}',cap=seal['search']['cap'],probes=2000,seed=1113270000+c['case'],timeout=min(1200,max(1,int(6500-elapsed))))
   calls.append(dict(member=m['name'],**summary(out)))
   if out['top']:
    r=out['top'][0];tie=(-r['score'],r['plaintext'],r['inverse_naming'],m['name'])
    if best is None or tie<best[0]:best=(tie,r,m)
   print('NULL_MEMBER',c['case'],m['name'],out['status'],out['nodes'],out['complete_leaves'],flush=True)
  card=features(best[1]['plaintext'])if best else None;rows.append(dict(kind='null',case=c['case'],family=c['family'],calls=calls,readable=bool(card and card['accepted_v3']),readability=card,best_member=best[2]['name']if best else None));write(G/'pilot_progress.json',rows)
 finalize(rows,seal)

def finalize(rows,seal,incomplete=None):
 plants=[r for r in rows if r['kind']=='plant'];nulls=[r for r in rows if r['kind']=='null'];calls=plants+[q for r in nulls for q in r['calls']]
 forecasts=[r['estimated_nodes']*r['seconds']/max(1,r['nodes'])for r in calls];forecast=122*max(forecasts,default=0)/2
 completeplants=sum(r['status']=='COMPLETE'and r['truth_seen']and r['accuracy_pass']for r in plants);nullpass=sum(all(q.get('all_legal_namings_unreadable',False)for q in r['calls'])for r in nulls)
 powered=completeplants>=3 and nullpass>=3 and seal['qualifying_framing']and incomplete is None;priced=bool(calls)and forecast<=2400 and incomplete is None and seal['qualifying_framing']
 status='POWERED_AND_PRICED'if powered and priced else'POWERED_NOT_PRICED'if powered else'NAMETREE_WALL'
 write(G/'pilot_all_rows.json',rows);write(R/'PILOT1113.json',dict(status=status,POWERED=powered,PRICED=priced,qualifying_framing=seal['qualifying_framing'],plants_success=completeplants,nulls_pass=nullpass,plants=plants,nulls=nulls,forecast_122_members_2_workers_seconds=forecast,forecast_basis='Maximum observed Knuth mean-node estimate times measured capped DFS seconds per visited node, times122/2. Estimates have reported Monte Carlo errors; zero observed probe leaves is not an emptiness certificate. Runtime excludes one-time compilation; probes charged separately.',incomplete=incomplete,detail=pin(G/'pilot_all_rows.json'),Eye_reads=0))
 clock('stage2_complete',status=status);checkpoint('stage2 '+status+' exact counts tree estimates and beam comparison')
if __name__=='__main__':seal()if sys.argv[-1]=='seal'else run()
