"""Independent saved-call, domain, input, output and Git-seal recount."""
from fn1074_common import *
def verify(p):
 path=Path(p['path']);path=path if path.is_absolute()else ROOT/path;assert path.is_relative_to(ROOT)or'NoitaEyePuzzle-lane'in str(path);assert path.stat().st_size==p['bytes']and sha(path)==p['sha256'],str(path)
def added(p):
 path=str(Path(p).relative_to(ROOT));commits=subprocess.check_output(['git','log','--format=%H','--diff-filter=A','--',path],cwd=ROOT,text=True).splitlines();assert commits,path;return commits[-1]
def ancestor(a,b):
 assert subprocess.run(['git','merge-base','--is-ancestor',a,b],cwd=ROOT).returncode==0

def main():
 clock('stage5_recount_before')
 # One early engineering invocation preceded the uniform call wrapper. Preserve
 # it explicitly rather than dropping its capped search from the recount.
 existing=[json.loads(x)for x in(G/'calls.jsonl').read_text().splitlines()]
 if not any(c['label']=='dev_uniform_manual'for c in existing):
  obj=read(G/'outputs/dev_uniform.json');c=dict(label='dev_uniform_manual',kind='free',model='RANK7',n=83,a=27,cap=30,limit=200000,interval=[0,6724],nominal_domain=558092,status=obj['status'],input=pin(G/'inputs/dev_uniform.json'),output=pin(G/'outputs/dev_uniform.json'),binary=pin(G/'free'),solutions=len(obj['solutions']),clock_visits=obj['clock_visits'],seconds=obj['seconds'],input_format='JSON ciphertext; equivalent stdin packet constructed in initial engineering command',development_only=True)
  with(G/'calls.jsonl').open('a')as f:f.write(canon(c)+'\n')
  write(R/'DEVELOPMENT_CALL1074.json',dict(call=c,seed=1074100000,key=[13,32,54],source='Uniform synthetic27-rank letters,then random glyph shuffle using the same RNG;no public/eye input. Pre-freeze engineering,never gate credit.',late_accounting=True))
  del obj
 calls=[json.loads(x)for x in(G/'calls.jsonl').read_text().splitlines()];assert len({c['label']for c in calls})==len(calls);groups=collections.defaultdict(lambda:dict(calls=0,complete=0,capped=0,nominal_covered=0,keys=0,structure_pruned=0));intervals=[]
 for c in calls:
  for field in ['input','output','binary']:verify(c[field])
  o=read(ROOT/c['output']['path']);n=c['n'];kind=c['kind'];model=c['model'];K=n if model in ['ROTATE7','BEATTY']else n-2 if model=='TWOHOLE'else n-1;sol=o.get('solutions',o.get('keys',[]));assert c['solutions']==len(sol)and c['status']==o['status']
  complete=o['status']in ['COMPLETE','STRUCTURE_REJECTED'];nominal=0;pruned=0
  if kind=='deferred':
   d=K*K*n;assert c['domain']==d and c['interval']==[0,d]
   if o['status']=='COMPLETE':assert o['visits']==d;nominal=d
   else:assert o['whole_domain_pruned']==d and o['visits']==0 and not sol;pruned=d
   interval=[0,d]
  else:
   end=K*K*(n*(n-1)if kind=='affine'else 1);lo,hi=c['interval'];assert o['clock_interval']==[lo,hi]and 0<=lo<hi<=end;d=(hi-lo)*n;assert c['nominal_domain']==d;interval=[lo,hi]
   if o['status']=='STRUCTURE_REJECTED':assert o['whole_domain_pruned']==d and not sol;pruned=d
   elif complete:assert o['clock_visits']==hi-lo;nominal=d
   else:assert 0<o['clock_visits']<=hi-lo and o['status']in ['SOLUTION_CAP','TIMEOUT'];assert kind=='free'
   if kind=='affine'and o['status']=='COMPLETE':assert o['nominal_visits']==d and o['q_trials']==n*o['body_pass'];assert sol==sorted(sol)
   if kind=='free':
    for s in sol:
     assert sorted(s['inverse'])==list(range(n));assert len(s['key'])==3;assert 0<=s['key'][0]<K and 0<=s['key'][1]<K and 0<=s['key'][2]<n
  label=c['label'];category='eye_parent'if label.startswith('eye_')and label.endswith('_parent')else'eye_null'if label.startswith('eye_')else'gate'if'_gate_'in label or'_weavegate_'in label else'pilot'if'_pilot_'in label else'engineering';g=groups[kind+'_'+category];g['calls']+=1;g['complete']+=complete;g['capped']+=not complete;g['nominal_covered']+=nominal;g['structure_pruned']+=pruned;g['keys']+=len(sol)
  intervals.append(dict(label=label,kind=kind,model=model,interval=interval,interval_units='complete keys'if kind=='deferred'else'map/clock pairs,83-reset subtrees'if kind=='affine'else'clock pairs with permutation search',complete=complete,nominal_keys_covered=nominal,key_independent_pruned=pruned,output_sha256=c['output']['sha256'],conservative_complete_clock_prefix=[interval[0],interval[1]if complete else interval[0]+max(0,o['clock_visits']-1)]if kind!='deferred'else None))
 seals=[];used=[]
 phases=[('FREE_PILOT','PILOT1074_free.json'),('AFFINE_PILOT','PILOT1074_affine.json'),('AFFINE_GATE','GATE1074_affine.json'),('AFFINE_WEAVEGATE','GATE_EXTRA1074_affine.json'),('DEFERRED_PILOT','DEFERRED_PILOT1074.json'),('DEFERRED_GATE','DEFERRED_GATE1074.json')]
 for phase,gradefile in phases:
  ip=R/f'{phase}_INPUT1074.json';op=R/f'{phase}_OUTPUT1074.json';ins=read(ip);outs=read(op);grades=read(R/gradefile);assert len(outs['outputs'])==2*len(ins['entries']);assert len(grades['grades'])==len(ins['entries'])
  for e in ins['entries']:
   for field in ['input','answer','null','certificate']:verify(e[field])
   assert e['noncopy']['unequal']>0;used.append(dict(book=e['book'],phase=phase,model=e['model'],case=e['case']))
  for o in outs['outputs']:assert any(c['label']==o['call']['label']and c['output']==o['call']['output']for c in calls)
  for s in grades['models']:
   gs=[g for g in grades['grades']if g['model']==s['model']];assert len(gs)==4 and sum(g['owner_pass']for g in gs)==s['passes']
  a,b,g=added(ip),added(op),added(R/gradefile);ancestor(a,b);ancestor(b,g);seals.append(dict(phase=phase,plants=len(ins['entries']),input_commit=a,output_commit=b,grade_commit=g,output_before_grade=True))
 eye=read(R/'EYE1074.json')['models']+read(R/'DEFERRED_EYE1074.json')['models'];nulls=read(R/'NULLS1074.json')['rows']+read(R/'DEFERRED_NULLS1074.json')['rows'];parentcalls=[c for c in calls if c['label'].startswith('eye_')and c['label'].endswith('_parent')];assert len(parentcalls)==len(eye);assert len(nulls)==4*len(eye)
 for e in eye:
  kind=e['kind'];name=e['model'];parents=[c for c in parentcalls if c['kind']==kind and c['model']==name];assert len(parents)==1 and parents[0]['status']=='COMPLETE';assert e['legal_keys']==parents[0]['solutions'];assert e['legal_keys']==0,'Returned keys require explicit independent semantic review'
  gs=read(R/f'GATE1074_{kind}_{name}.json')['summary'];assert gs['passed']and gs['passes']>=3
  ns=[r for r in nulls if r['model']==name];assert len(ns)==4;assert e['null']['emitting_nulls']==sum(r['keys']>0 for r in ns)
  for r in ns:
   verify(r['packet']);verify(r['certificate']);cert=read(ROOT/r['certificate']['path']);assert all(cert['checks'].values())and cert['original_windows']==18 and cert['all_original_isomorphs_preserved']
 for np,kp in [('NULLS1074.json','EYE_KEY_SEAL1074.json'),('DEFERRED_NULLS1074.json','DEFERRED_EYE_KEY_SEAL1074.json')]:ancestor(added(R/np),added(R/kp))
 for p in read(R/'PINS1074.json')['files']:verify(p)
 for p in read(R/'MODEL1074.json')['solver']+read(R/'MODEL1074.json')['binaries']:verify(p)
 for p in read(R/'DEFERRED_MODEL1074.json')['implementations']+[read(R/'DEFERRED_MODEL1074.json')['binary']]:verify(p)
 clockrows=[json.loads(x)for x in(R/'CLOCK1074.jsonl').read_text().splitlines()]
 for phase in ['free_pilot','affine_pilot','affine_gate','affine_weavegate','deferred_pilot','deferred_gate']:
  a=next(r['awake_seconds']for r in clockrows if r['stage']==phase+'_outputs_sealed');b=next(r['awake_seconds']for r in clockrows if r['stage']==phase+'_grade_before');assert a<b
 write(R/'SOURCE_USE1074.json',dict(used_ids=sorted({e['book']for e in used}),books=used,training=[11,84],gate_books_disjoint_from_pilots=not({e['book']for e in used if'GATE'in e['phase']}&{e['book']for e in used if'PILOT'in e['phase']})))
 assert read(R/'SOURCE_USE1074.json')['gate_books_disjoint_from_pilots'];assert read(R/'SEED_REPLAY1074.json')['status']=='PASS';assert read(R/'ANATOMY1074.json')['status']=='PASS'
 # Exclude all replay trees from the compact bulk manifest.
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and not any(part.startswith('replay')for part in p.relative_to(G).parts)]
 write(R/'GENERATED_MANIFEST1074.json',dict(files=files,regenerate=f'{PY} scripts/fn1074_regenerate.py --output generated/fn1074/replay_fresh',dependencies='Python3.12,numpy,clang++C++17;all libraries one thread;public normalized Gutenberg sources pinned in SOURCES1074 and DEFERRED_SOURCES1074.',seeds='1074xxxxxx frozen in MODEL1074 and DEFERRED_MODEL1074',no_eye_replay=True))
 write(R/'RECOUNT1074.json',dict(status='PASS',calls=len(calls),groups=dict(groups),intervals=intervals,seals=seals,eye_runs=len(eye),eye_nominal_domain=sum(e['domain']for e in eye),eye_keys=sum(e['legal_keys']for e in eye),eye_readable=sum(e['readable_admissions']for e in eye),eye_null_packets=len(nulls),eye_null_emissions=sum(r['keys']>0 for r in nulls),source_use=pin(R/'SOURCE_USE1074.json'),replay=pin(R/'SEED_REPLAY1074.json'),anatomy=pin(R/'ANATOMY1074.json'),scope='Saved-call and exact interval/pruning recount, tiny independent exhaustive controls, independent literal all-nine synthetic witnesses,Git ancestry seals. No second Eye census. Capped free prefixes receive no whole-domain credit.',independent_native_all_naming_oracles=4,independent_python_finite_key_oracles=16,oracle_controls=[pin(R/'CONTROLS1074.json'),pin(R/'DEFERRED_CONTROLS1074.json')],numerical_workers=1,subagents=0,protected1009_touched=False));clock('stage5_recount_complete');checkpoint('independent domains, output seals, source use and replay recount')
if __name__=='__main__':main()
