"""Stage5 release requires a pushed protocol; no Eye loader runs on import."""
from frame950_native import *
from frame950_parents import structural

def freeze():
 passed=[c for c in read(R/'GATE_RESULTS.json')['cells']if c['label']=='GATE_PASSES'];rows=[]
 for c in passed:
  v=V[c['variant']];vi=VARIANTS.index(v);ri=RULES.index(c['rule']);cfg=read(R/f'GATE_CONFIG950_{c["cell"]}.json');rows.append(dict(cell=c['cell'],rule=c['rule'],variant=v['id'],null_seeds=[950800000+vi*10000+ri*1000+j*100 for j in range(4)],cap_seconds=cfg['case_cap_seconds'],maximum_cap_seconds=900))
 cfg=dict(cells=rows,raw_path='data/derived/messages.json',raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'],adapter='933 exact names/order; K0 retains original c0, others drop c0. Continuous groups/initial-advance domains exactly MENU_FREEZE.json.',model_sha256=sha(ROOT/'scripts/frame950_engine.cpp'),native_sha256=sha(ROOT/'scripts/frame950_native.py'),gate_results_sha256=sha(R/'GATE_RESULTS.json'),script_sha256=sha(Path(__file__)),ranking='Same frozen variant/rule order; four independently certified parent nulls first in every cell; any nonzero null legal keys or cap blocks that Eye search; stop all subsequent Eye cells on first accepted candidate.',selection='lexicographically first legal key and framing advance; B2 additionally frozen v3',depth='Observed per-segment legal prefix maxima at executed exact search nodes, projected onto bodies; certified achievable prefixes, lower bounds on full-domain maxima because other bodies prune. Empty warmup label sets give no late trace. No claim of independent exhaustive per-body maxima.',aggregate_cap_seconds=7200,raw_reads=1,known_all9_metadata='lengths, shared openings, no doubles, c1 reset82 are historical facts; no held-out statistical credit')
 write(R/'EYE_FREEZE.json',cfg)
 (R/'EYE_RUN950.md').write_text('''# Frozen Eye run950

This protocol and EYE_FREEZE.json must be committed AND pushed before the single raw read. Only cells with GATE_PASSES are authorized; the base framing is excluded. Exact raw source, SHA and body names are in EYE_FREEZE.json. The framed array is deterministically `[messages[n]["values"] for n in names]` for K0 and `[messages[n]["values"][1:] for n in names]` for all other active variants; their continuous segments are the ordered concatenations specified by MENU_FREEZE.json. Arrays are materialized only after release, under ignored generated storage, with committed hashes and dimensions.

For each passing cell, four new Eye-parent nulls are built with the frozen copied942/904/759 kernel and seeds. Their histogram, opening/fork values, detected isomorphs/borders and no doubles must independently certify BEFORE search. All four null searches finish before the Eye search; any null key (even v3-rejected), failed certification or cap blocks that cell. Caps are frozen per-cell gate caps, always <=15 machine minutes; caps mean unresolved, never rejection. One numerical worker, global120-machine-minute ceiling.

One exact whole-key Eye search follows only if all four nulls are empty. Every recorded key independently re-encrypts every framed output with the literal physical engine and Python deck-pull model. Any accepted candidate stops all later Eye cells and is reported with its full key/text; readability goes to Tier2 verification, never interpretation. There is no language-guided key pruning. B2 retains exact946 full-text v3. Per-body depths are labeled observed achievable-prefix LOWER BOUNDS under the joint search; no all-key maximum is inferred after pruning in another body. Zero warmup candidates and zero completed keys are distinguished.
''')

def run():
 cfg=read(R/'EYE_FREEZE.json');assert cfg['cells'],'NO_CERTIFIED_CELL';assert cfg['script_sha256']==sha(Path(__file__));assert cfg['model_sha256']==sha(ROOT/'scripts/frame950_engine.cpp');assert cfg['native_sha256']==sha(ROOT/'scripts/frame950_native.py')
 # A commit containing exact protocol bytes must be an ancestor of origin/main.
 paths=[R/'EYE_RUN950.md',R/'EYE_FREEZE.json'];commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 for p in paths:assert subprocess.check_output(['git','show',commit+':'+str(p.relative_to(ROOT))])==p.read_bytes(),'PROTOCOL_NOT_COMMITTED'
 subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],check=True)
 assert not(R/'RAW_READ_STARTED.json').exists(),'NO_SECOND_RAW_READ'
 write(R/'RAW_READ_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),release_commit=commit,freeze_sha256=sha(R/'EYE_FREEZE.json')))
 raw=(ROOT/cfg['raw_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==cfg['raw_sha256'];data=json.loads(raw)['messages'];base=[data[n]['values'][1:]for n in cfg['names']];keep=[data[n]['values']for n in cfg['names']];assert list(map(len,base))==L;assert all(type(c)is int and 0<=c<83 for b in keep for c in b)
 write(G/'eye/RAW_FRAMED.json',dict(base=base,keep0=keep));write(R/'INPUT_RECEIPT.json',dict(source_sha256=cfg['raw_sha256'],raw_reads=1,release_commit=commit,variants={v:dict(lengths=list(map(len,keep if V[v].get('keep0')else base)),ciphertext_sha256=digest(keep if V[v].get('keep0')else base))for v in {c['variant']for c in cfg['cells']}},arrays=str((G/'eye/RAW_FRAMED.json').relative_to(R))))
 e=Engine();ind=Independent();start=time.monotonic();results=[];depthrows=[]
 for c in cfg['cells']:
  ident=c['cell'];v=V[c['variant']];rule=c['rule'];cipher=keep if v.get('keep0')else base;seals=[];blocked=False
  # Generate/certify all nulls before any search in this cell.
  for j,seed in enumerate(c['null_seeds']):
   ct,certificate=structural(cipher,seed,v);write(G/f'eye/inputs/{ident}_NULL{j}.json',dict(ciphertext=ct,certificate=certificate))
  for kind,j in [('NULL',j)for j in range(4)]+[('EYE',0)]:
   name=ident+('_EYE'if kind=='EYE'else f'_NULL{j}');clock('stage5_'+name)
   if kind=='EYE'and blocked:break
   if used()+time.monotonic()-start+c['cap_seconds']+120>=7200:
    results.append(dict(cell=ident,rule=rule,variant=v['id'],label='INCOMPLETE',reason='Remaining numerical machine budget',null_outputs=seals));blocked=True;break
   ct=cipher if kind=='EYE'else read(G/f'eye/inputs/{ident}_NULL{j}.json')['ciphertext'];labels,ls=e.labels(ct,rule,v);write(G/f'eye/inputs/{name}_SEARCH.json',dict(ciphertext=ct,labels=labels));out=e.search(ct,labels,rule,v,cap=c['cap_seconds']);out['label_stats']=ls
   # Capture trace immediately, before any other native search.
   ds=(C.c_int*9)();e.lib.depth950_get(ds);segment_depth=list(ds)[:len(v['groups'])];bdepth=[0]*9;blens=lengths(v)
   for group,n in zip(v['groups'],segment_depth):
    preceding=0
    for b in group:bdepth[b]=max(0,min(blens[b],n-preceding));preceding+=blens[b]
   out['observed_segment_depths']=segment_depth;out['observed_body_prefix_depths']=bdepth;out['depth_scope']=cfg['depth']
   accepted=[]
   for h in out['hits']:
    assert ind.run(h['plaintext'],h['key'],rule,v,h['advance'])[0]==ct
    from frame950_model import framed
    assert framed(h['plaintext'],h['key'],rule,v,h['advance'])[0]==ct
    if rule=='B2':
     from frame950_v3 import accepted as v3
     h['accepted_v3']=v3(h['plaintext'])
    if h.get('accepted_v3',True):accepted.append(h)
   op=G/f'eye/outputs/{name}.json';write(op,out);sr=dict(name=name,kind=kind,path=str(op.relative_to(R)),sha256=sha(op),keys=len(out['hits']),accepted_keys=len(accepted),labels=len(labels),capped=bool(out['stats']['capped']),seconds=out['seconds']);seals.append(sr);depthrows.append(dict(cell=ident,kind=kind,index=j,body_depths=bdepth,segment_depths=segment_depth,labels=len(labels),scope=cfg['depth']))
   if kind=='NULL'and(out['hits']or out['stats']['capped']):blocked=True
   if kind=='EYE':
    label='EYE_CANDIDATE'if accepted else'INCOMPLETE'if out['stats']['capped']else'EYE_EMPTY';r=dict(cell=ident,rule=rule,variant=v['id'],label=label,outputs=seals,legal_keys=len(out['hits']),accepted_keys=len(accepted),body_depths=bdepth)
    if accepted:r['candidates']=[dict(key=h['key'],advance=h['advance'],texts=[''.join(ABC[x]for x in b)for b in h['plaintext']])for h in accepted];print('EYE_CANDIDATE '+canon(r['candidates']),flush=True)
    results.append(r);write(R/f'EYE_{ident}_RESULT.json',r)
    if accepted:write(R/'EYE_RESULTS.json',dict(results=results,stop_on_candidate=True));write(R/'DEPTH.json',dict(rows=depthrows,scope=cfg['depth']));return
  if blocked and not any(r['cell']==ident for r in results):
   r=dict(cell=ident,rule=rule,variant=v['id'],label='NULL_ACCEPTS'if any(s['keys']for s in seals)else'INCOMPLETE',outputs=seals,eye_run=False);results.append(r);write(R/f'EYE_{ident}_RESULT.json',r)
 write(R/'EYE_RESULTS.json',dict(results=results,stop_on_candidate=False));write(R/'DEPTH.json',dict(rows=depthrows,scope=cfg['depth']))
if __name__=='__main__':stage('stage5_'+sys.argv[1],{'freeze':freeze,'run':run}[sys.argv[1]])
