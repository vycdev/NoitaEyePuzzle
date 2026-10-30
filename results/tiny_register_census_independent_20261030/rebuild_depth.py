import datetime,itertools,json,math,pathlib,subprocess,sys
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P));import oracle
G=P/'generated';dest=G/'empty_depth_rebuild';dest.mkdir(exist_ok=False)
sealed=json.loads((P/'SEALED_CENSUS.json').read_text());old=sealed['rows']; rebuilt=[]
for r in old:
 n,y,a,o=(r[k] for k in ('n','y','a','observable'))
 v=json.loads(subprocess.check_output([str(G/'depth_census'),str(n),str(y),str(a),str(int(o))],text=True));
 for k in ('tables','covered','minimized','guaranteed','nonabelian','connected','same_input_merges','group_orders'):assert v[k]==r[k],(n,y,a,k)
 rebuilt.append(v);print(datetime.datetime.now(datetime.timezone.utc).isoformat(),n,y,a,o,flush=True)
(dest/'census.json').write_text(json.dumps(rebuilt,indent=2)+'\n')
source=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/single_register_commutation_20261030'); producer=json.loads((source/'CENSUS.json').read_text());replay=json.loads((source/'CENSUS_REPLAY.json').read_text());diff=[];witnesses=0;fields=['bounded_disagreements','machines','banks','covered','aliases','guaranteed','nonabelian','connected','connected_nonabelian','merging','group_orders','actual_noncommuting_pairs']
for r in rebuilt:
 n,y,a,o=(r[k] for k in ('n','y','a','observable'));family='observable_permutation_classes' if o else 'unrestricted'
 q=next(x for x in producer[family] if (x['states'],x['outputs'],x['inputs'])==(n,y,a))
 translated={'bounded_disagreements':r['bounded_disagreements'],'machines':r['tables'],'banks':r['tables'] if o else math.perm(y,a)**n,'covered':r['covered'],'aliases':r['aliases_allpair'],'guaranteed':r['guaranteed'],'nonabelian':r['nonabelian'],'connected':r['connected'],'connected_nonabelian':r['connected_nonabelian'],'merging':r['same_input_merges'],'group_orders':r['group_orders'],'actual_noncommuting_pairs':r['actual_noncommuting_pairs']}
 for field in fields:
  if translated[field]!=q[field]:diff.append([family,n,y,a,field,translated[field],q[field]])
 z=next(x for x in replay['cells'] if (x['family'],x['states'],x['outputs'],x['inputs'])==(family,n,y,a))
 if z['machines']!=r['tables']:diff.append(['replay',n,y,a])
 for prefix in ('first_nonabelian','first_connected_nonabelian'):
  bank=q[prefix+'_bank'];t=q[prefix+'_transition']
  if bank:
   b=[bank[i*a:(i+1)*a] for i in range(n)];t=[t[i*a:(i+1)*a] for i in range(n)]
   assert all(len(set(v))==a for v in b)
   assert all(b[s][x] not in b[t[s][x]] for s in range(n) for x in range(a))
   analysis=oracle.analyze(b,t,y);assert analysis[2] and analysis[3] and (not prefix.startswith('first_connected') or analysis[4]);witnesses+=1
s3=json.loads((P/'INSTRUMENT.json').read_text())['s3'];q=json.loads((source/'CROSS_INPUT_FORK.json').read_text());assert (q['states'],q['outputs'],q['inputs'],q['generated_group_order'],q['group_noncommuting_unordered_pairs'],q['guaranteed_ordered_pairs'])==(6,5,3,6,s3['noncommuting_pairs'],36)
assert set(map(tuple,q['output_group']))==set(map(tuple,s3['maps']))
summary=[]
for o in (False,True):
 rr=[r for r in rebuilt if r['observable']==o];summary.append({'observable':o,'cells':len(rr),**{k:sum(r[k] for r in rr) for k in ('tables','covered','minimized','guaranteed','nonabelian','connected','same_input_merges')}})
original=json.loads((P/'INDEPENDENT_REPORT.json').read_text());assert summary==original['independent_summary']
report={'status':'MATCH' if not diff else 'DISAGREEMENT','differences':diff,'cells':len(rebuilt),'matched_fields':fields,'producer_witnesses_checked':witnesses,'replay_machine_counts_checked':len(rebuilt),'uncompared':'timings and first-witness ordering excluded; depth-10 paired-graph check is not a word census','summary':summary,'s3_group_and_invariants_match':True}
(dest/'comparison.json').write_text(json.dumps(report,indent=2)+'\n');(P/'COMPARISON.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
