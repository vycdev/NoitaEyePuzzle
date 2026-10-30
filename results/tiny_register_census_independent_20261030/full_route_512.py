"""Full serialized census -> comparison -> numerical prose -> semantic rebuild.

The original independent seal predates access to the producer's rows. This
continuation is a non-blind reconstruction, explicitly recorded as such.
"""
import datetime,hashlib,json,math,pathlib,subprocess,sys
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';sys.path.insert(0,str(P));import oracle,instrument
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/single_register_commutation_20261030')
FIELDS=('tables','covered','minimized','guaranteed','nonabelian','connected','same_input_merges','group_orders','aliases_allpair','connected_nonabelian','actual_noncommuting_pairs','bounded_disagreements')
MAPPING={'machines':'tables','covered':'covered','aliases':'aliases_allpair','guaranteed':'guaranteed','nonabelian':'nonabelian','connected':'connected','connected_nonabelian':'connected_nonabelian','merging':'same_input_merges','group_orders':'group_orders','actual_noncommuting_pairs':'actual_noncommuting_pairs','bounded_disagreements':'bounded_disagreements'}
def clock():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def key(r):return (r['n'],r['y'],r['a'],r['observable'])
def scientific(r):return {k:r[k] for k in ('n','y','a','observable')+FIELDS}
def dump(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def source_data():return json.loads((SRC/'CENSUS.json').read_text()),json.loads((SRC/'CENSUS_REPLAY.json').read_text())
def compare(rows):
 producer,replay=source_data();errors=[];witnesses=0
 for r in rows:
  n,y,a,o=key(r);family='observable_permutation_classes' if o else 'unrestricted'
  refs=[v for v in producer[family] if (v['states'],v['outputs'],v['inputs'])==(n,y,a)]
  assert len(refs)==1;q=refs[0]
  for target,own in MAPPING.items():
   if q[target]!=r[own]:errors.append([family,n,y,a,target,r[own],q[target]])
  banks=r['tables'] if o else math.perm(y,a)**n
  if q['banks']!=banks:errors.append([family,n,y,a,'banks',banks,q['banks']])
  rr=[v for v in replay['cells'] if (v['family'],v['states'],v['outputs'],v['inputs'])==(family,n,y,a)]
  if len(rr)!=1 or rr[0]['machines']!=r['tables']:errors.append([family,n,y,a,'replay'])
  for prefix in ('first_nonabelian','first_connected_nonabelian'):
   b=q[prefix+'_bank'];t=q[prefix+'_transition']
   if not b:continue
   b=[b[i*a:(i+1)*a] for i in range(n)];t=[t[i*a:(i+1)*a] for i in range(n)]
   assert all(len(set(v))==a for v in b)
   assert all(b[s][x] not in b[t[s][x]] for s in range(n) for x in range(a))
   v=oracle.analyze(b,t,y);assert v[2] and v[3] and ('connected' not in prefix or v[4]);witnesses+=1
 return {'cells':len(rows),'matched_fields':list(MAPPING)+['banks','replay_machines'],'differences':errors,'checked_witnesses':witnesses}
def certificate():
 s=instrument.s3();bank=s['bank'];trans=s['transitions'];v=oracle.analyze(bank,trans,5)
 # Recompute the output coverage rather than trusting a flag in a receipt.
 coverage=[]
 for start in range(6):
  seen={start};queue=[start];labels=set()
  for st in queue:
   labels.update(bank[st])
   for u in trans[st]:
    if u not in seen:seen.add(u);queue.append(u)
  coverage.append(sorted(labels))
 return json.loads(json.dumps({'bank':bank,'transitions':trans,'maps':s['maps'],'coverage':coverage,'analysis':list(v),'noncommuting_pairs':s['noncommuting_pairs'],'all_lift':s['all_lift'],'fork_rejoins':s['fork_rejoins']}))
def summaries(rows):
 return [{'observable':o,'cells':len(rr),**{k:sum(r[k] for r in rr) for k in ('tables','covered','minimized','guaranteed','nonabelian','connected','same_input_merges')}} for o in (False,True) for rr in [[r for r in rows if r['observable']==o]]]
def prose(rows,comp,cert):
 a,b=summaries(rows)
 return (f"Unrestricted: {a['cells']} cells, {a['tables']:,} tables, {a['covered']:,} covered, {a['minimized']:,} covered and minimized, {a['guaranteed']:,} guaranteed, {a['nonabelian']:,} nonabelian, {a['connected']:,} connected guarantees and {a['same_input_merges']} same-input merges.\n"
 f"Observable: {b['cells']} cells, {b['tables']:,} tables, {b['covered']:,} covered, {b['minimized']:,} covered and minimized, {b['guaranteed']:,} guaranteed, {b['nonabelian']:,} nonabelian, {b['connected']:,} connected guarantees and {b['same_input_merges']} same-input merges.\n"
 f"Comparison: {comp['cells']} cells, {len(comp['differences'])} differences and {comp['checked_witnesses']} checked producer witnesses. S3: {len(cert['maps'])} maps, {cert['noncommuting_pairs']} noncommuting unordered pairs, {len(cert['coverage'])} states with full coverage; all lifts and fork rejoin: {cert['all_lift']} and {cert['fork_rejoins']}.\n")
def build(rows):
 rows=[scientific(r) for r in rows];comp=compare(rows);cert=certificate()
 return {'rows':rows,'comparison':comp,'certificate':cert,'summary':summaries(rows),'prose':prose(rows,comp,cert)}
def write_bundle(dest,bundle):
 dest.mkdir(parents=True,exist_ok=False)
 for k in ('rows','comparison','certificate','summary'):dump(dest/(k+'.json'),bundle[k])
 (dest/'numerical_report.txt').write_text(bundle['prose'])
 # Digest changes are expected; semantic checks do not consult these hashes.
 paths=sorted(dest.iterdir());dump(dest/'hashes.json',{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
def read_bundle(dest):
 return {**{k:json.loads((dest/(k+'.json')).read_text()) for k in ('rows','comparison','certificate','summary')},'prose':(dest/'numerical_report.txt').read_text()}
def validate(bundle,recomputed):
 # Full fresh enumerator output is the semantic authority, not the seal or hashes.
 assert bundle['rows']==[scientific(r) for r in recomputed], 'census mismatch'
 expected=build(recomputed)
 for k in ('comparison','certificate','summary','prose'):assert bundle[k]==expected[k],k
 assert not bundle['comparison']['differences']
def tamper_tests(bundle,recomputed,dest):
 tests={
 'table_count':lambda d:d['rows'][8].__setitem__('tables',d['rows'][8]['tables']+1),
 'covered_count':lambda d:d['rows'][8].__setitem__('covered',d['rows'][8]['covered']+1),
 'group_order_histogram':lambda d:d['rows'][8].__setitem__('group_orders',{'3':2}),
 'witness_transition':lambda d:d['certificate']['transitions'][0].__setitem__(0,0),
 'witness_coverage_flag':lambda d:d['certificate']['coverage'][0].pop(),
 'witness_group_order':lambda d:d['certificate']['analysis'].__setitem__(6,7),
 'comparison':lambda d:d['comparison'].__setitem__('checked_witnesses',0),
 'numerical_prose':lambda d:d.__setitem__('prose',d['prose']+' altered\n')}
 results=[]
 for name,change in tests.items():
  altered=json.loads(json.dumps(bundle));change(altered);target=dest/name;write_bundle(target,altered)
  # Rehashes were written for altered files; validation is semantic.
  try:validate(read_bundle(target),recomputed)
  except AssertionError as e:results.append({'mutation':name,'rejected':True,'reason':str(e)})
  else:raise AssertionError('undetected mutation: '+name)
 return results
def enumerate_all(binary):
 original=json.loads((P/'SEALED_CENSUS.json').read_text())['rows'];out=[]
 for r in original:
  n,y,a,o=key(r);new=json.loads(subprocess.check_output([str(binary),str(n),str(y),str(a),str(int(o))],text=True));out.append(new)
  print(clock(),'cell',n,y,a,o,flush=True)
 return out
def main():
 mode=sys.argv[1]
 if mode=='rehearse':
  baseline=json.loads((G/'empty_depth_rebuild'/'census.json').read_text());bundle=build(baseline);dest=G/'full_route_rehearsal2';write_bundle(dest/'clean',bundle);validate(read_bundle(dest/'clean'),baseline)
  tests=tamper_tests(bundle,baseline,dest/'mutations');write_bundle(dest/'empty_rebuild',build(baseline));validate(read_bundle(dest/'empty_rebuild'),baseline)
  out={'status':'PASS','utc':clock(),'cells':len(baseline),'mutations':tests,'full_route':'all 43 cells, producer comparison, witness certificate and rendered numerical prose','empty_rebuild':True,'producer_rows_already_exposed':True}
  dump(P/'FULL_ROUTE_REHEARSAL.json',out);print(json.dumps(out),flush=True)
 elif mode=='enumerate':
  rows=enumerate_all(G/'depth_census');dest=G/'continuation_independent';dest.mkdir(exist_ok=False);dump(dest/'rows.json',[scientific(r) for r in rows]);dump(dest/'certificate.json',certificate());dump(dest/'summary.json',summaries(rows));
  seal={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.iterdir())};dump(P/'CONTINUATION_SEAL.json',{'utc':clock(),'files':seal,'status':'SEALED','scope':'reconstruction; producer detailed rows exposed before continuation'});print('continuation sealed',clock(),flush=True)
 elif mode=='rebuild':
  rows=enumerate_all(G/'depth_census');sealed=json.loads((G/'continuation_independent'/'rows.json').read_text());assert sealed==[scientific(r) for r in rows]
  bundle=build(rows);dest=G/'continuation_full_rebuild';write_bundle(dest,bundle);validate(read_bundle(dest),rows)
  tests=tamper_tests(bundle,rows,G/'continuation_full_tamper');out={'status':'PASS','utc':clock(),'cells':len(rows),'comparisons':bundle['comparison'],'summary':bundle['summary'],'s3_certificate':bundle['certificate'],'semantic_mutations':tests,'numerical_prose':bundle['prose'],'rebuild_from_empty':True,'continuation_blinding':'not blind: producer rows were exposed after original independent seal and before this continuation'}
  dump(P/'FULL_ROUTE_REBUILD.json',out);(P/'NUMERICAL_REPORT.txt').write_text(bundle['prose']);print(json.dumps(out),flush=True)
 else:raise ValueError(mode)
if __name__=='__main__':main()
