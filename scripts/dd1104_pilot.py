"""Synthetic whole-message power, opening pruning, and frozen1099 leaf sample."""
from dd1104_runtime import *
from dd1104_seeded import *
from dd1104_source import source_join,make_null,build_detectors
SHAPE=[2,2,2,5,9,5,9,9,9]

def prepare():
 clock('stage2_prepare_before');build_detectors();rows=[];preserved=[]
 for i in range(2):
  for kind in ['plant','null']:
   src=ROOT/f'generated/op1099/inputs/pilot{i}_{kind}.json';f=next(z for z in read(ROOT/'results/openpair_1099_20261106/PILOT_INPUT_SEAL1099.json')['cases']if z['case']==i and z['kind']==kind);assert sha(src)==f['input']['sha256'];dest=G/f'inputs/pilot{i}_{kind}.json';dest.write_bytes(src.read_bytes());rows.append(dict(case=i,kind=kind,recipe='PORT10',input=pin(dest)));preserved.append(pin(src))
  src=ROOT/f'generated/op1099/answers/pilot{i}.json';dest=G/f'answers/pilot{i}.json';dest.write_bytes(src.read_bytes());preserved.append(pin(src))
 # Fresh exposed source/key draws on already-public development books. No fresh
 # owner-gate credit or unused-book transfer is asserted for these price controls.
 oldbooks=read(ROOT/'results/cribdeck_1089_20261106/SOURCE_development1089.json')['books']
 for i,name in enumerate(['TOPDECK','BANK2'],2):
  old=oldbooks[i-2];src=ROOT/f'generated/op1099/books/A27_{old["book"]}.txt'
  if not src.exists():src=ROOT/old['normalized']['path']
  assert src.exists()and sha(src)==old['normalized']['sha256'];dest=G/f'books/A27_{old["book"]}.txt';dest.parent.mkdir(exist_ok=True);dest.write_bytes(src.read_bytes())
  m=recipe(name);seed=1104200000+i-2;h=classes(m,seed);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma);pt,prov,copies=source_join(m,seed,dest.read_text(),h);ct=encode(m,pt,sigma,h)
  write(G/f'answers/pilot{i}.json',dict(recipe=m,seed=seed,book=old['book'],plaintext=pt,naming=sigma,classmap=h,ciphertext=ct,provenance=prov,copies=copies));null,cert=make_null(m,ct,seed+1000,truth=None);write(G/f'inputs/pilot{i}_null_certificate.json',cert)
  for kind,packet in [('plant',ct),('null',null)]:
   dest=G/f'inputs/pilot{i}_{kind}.json';write(dest,dict(recipe=m,ciphertext=packet));rows.append(dict(case=i,kind=kind,recipe=name,input=pin(dest)))
 write(R/'PILOT_INPUT_SEAL1104.json',dict(cases=rows,preserved_prior_inputs=preserved,fresh_exposed_only=True,fresh_exposed_book_ids=[oldbooks[i]['book']for i in range(2)],fresh_gate_plants=0));clock('stage2_prepare_complete',packets=len(rows))

def domains(i):
 clock('stage2_domains_before',case=i);rows=[]
 for kind in ['plant','null']:
  x=read(G/f'inputs/pilot{i}_{kind}.json');d=Domain(x['recipe'],x['ciphertext']).run()
  if kind=='plant':
   a=read(G/f'answers/pilot{i}.json');assert d.witness_check(a['plaintext'],a['naming'],a['classmap'])
  p=G/f'outputs/base_{i}_{kind}.json';write(p,d.summary());rows.append(dict(case=i,kind=kind,recipe=x['recipe']['name'],summary=d.summary(),artifact=pin(p)))
 write(R/f'POWER{i}_1104.json',dict(rows=rows,plants_killed=0,nulls_killed=sum(z['summary']['status']=='EMPTY'for z in rows if z['kind']=='null')));clock('stage2_domains_complete',case=i)

def pair_prune(i):
 clock('stage2_pairs_before',case=i);rows=[]
 for kind in ['plant','null']:
  x=read(G/f'inputs/pilot{i}_{kind}.json');base=Domain(x['recipe'],x['ciphertext']).run();pairs=[];calls=[];tick=time.monotonic()
  if not base.fail:
   for pair in itertools.product(range(27),repeat=2):
    q=conditioned(base,pair);calls.append(dict(pair=list(pair),status='EMPTY'if q.fail else'OPEN',seconds=q.seconds))
    if not q.fail:pairs.append(list(pair))
  if kind=='plant':assert read(G/f'answers/pilot{i}.json')['plaintext'][0][:2]in pairs
  nine=[];rng=random.Random(1104220000+i)
  for k in range(128):
   path=[rng.randrange(27)for _ in range(9)];q=copy.deepcopy(base)
   for b,body in enumerate(q.paths):
    for t in range(SHAPE[b]):q.narrow(q.letters[body[t]],1<<path[t],dict(kind='NINE_PATH',body=b,position=t))
   q.run();nine.append(dict(path=path,status='EMPTY'if q.fail else'OPEN'))
  p=G/f'outputs/prune_{i}_{kind}.json';write(p,dict(pairs=pairs,calls=calls,nine_paths=nine));rows.append(dict(case=i,kind=kind,recipe=x['recipe']['name'],pairs_survive=len(pairs),pairs_excluded=729-len(pairs),pair_excluded_share=1-len(pairs)/729,nine_path_sample=128,nine_paths_excluded=sum(z['status']=='EMPTY'for z in nine),nine_excluded_share=sum(z['status']=='EMPTY'for z in nine)/128,seconds=time.monotonic()-tick,artifact=pin(p)))
 write(R/f'PRUNE{i}_1104.json',dict(rows=rows,uniform_path_sample_seed=1104220000+i,nine_paths_sampling_only=True));clock('stage2_pairs_complete',case=i)

def leaves(i):
 clock('stage2_leaves_before',case=i);f=read(R/'DOMAIN1104.json');sample=f['stage2_sample'];rows=[]
 for kind in ['plant','null']:
  x=read(G/f'inputs/pilot{i}_{kind}.json');base=Domain(x['recipe'],x['ciphertext']).run();calls=[]
  true=read(G/f'answers/pilot{i}.json')['plaintext'][0][:2];pairs=sample+([]if true in sample else[true])
  for j,pair in enumerate(pairs):
   o=solve_seeded(x['recipe'],x['ciphertext'],pair,cap=5,limit=256,base=base);p=G/f'outputs/leaf_{i}_{kind}_{j:03d}.json';write(p,o)
   calls.append(dict(pair=pair,random_sample=j<180,true_pair=pair==true,status=o['status'],classes=len(o['witnesses']),seconds=o['seconds'],domain_EMPTY=o['domain_proved_EMPTY'],output=pin(p)))
   if j%20==19:clock('pilot_progress',case=i,kind=kind,leaves=j+1,complete=sum(z['status']=='COMPLETE'for z in calls))
  out=G/f'outputs/leaves_{i}_{kind}_sealed.json';write(out,dict(calls=calls,global_complete=len(calls)==729 and all(z['status']=='COMPLETE'for z in calls)));rows.append(dict(case=i,kind=kind,output=pin(out)))
 write(R/f'LEAF_SEAL{i}_1104.json',dict(rows=rows,before_any_answer_grading=True,exposed_development_only=True));clock('stage2_leaves_complete',case=i)

def grade():
 clock('stage2_grade_before');power=[];prune=[];rows=[]
 for i in range(4):power+=read(R/f'POWER{i}_1104.json')['rows']
 for i in range(2):
  prune+=read(R/f'PRUNE{i}_1104.json')['rows']
  for r in read(R/f'LEAF_SEAL{i}_1104.json')['rows']:
   x=read(ROOT/r['output']['path']);sample=[z for z in x['calls']if z['random_sample']];complete=sum(z['status']=='COMPLETE'for z in sample);mean=sum(z['seconds']for z in sample)/180
   rows.append(dict(case=i,kind=r['kind'],sample=180,complete=complete,completion_share=complete/180,empty=sum(z['status']=='COMPLETE'and not z['classes']for z in sample),legal_complete=sum(z['status']=='COMPLETE'and z['classes']>0 for z in sample),capped=180-complete,emitted_classes=sum(z['classes']for z in sample),domain_empty=sum(z['domain_EMPTY']for z in sample),mean_leaf_seconds=mean,true_leaf=next(z for z in x['calls']if z['true_pair']),seal=r['output']))
 plants=[z for z in power if z['kind']=='plant'];nulls=[z for z in power if z['kind']=='null'];assert all(z['summary']['status']=='OPEN'for z in plants)
 price=729*(max(z['mean_leaf_seconds']for z in rows if z['kind']=='plant')+4*max(z['mean_leaf_seconds']for z in rows if z['kind']=='null'))/2
 rate=sum(z['complete']for z in rows)/720;passed=rate>=.5 or price<=4500
 write(R/'PILOT1104.json',dict(status='PASS'if passed else'DOMAIN_WEAK',plants_killed=0,plants_total=4,nulls_killed=sum(z['summary']['status']=='EMPTY'for z in nulls),nulls_total=4,power=power,PORT10_pruning=prune,leaves=rows,sampled_completion_share=rate,one_parent_four_null_729trees_two_workers_seconds=price,price_extrapolation=True,price_basis='Maximum sample plant and null means,including domain conditioning and CP setup;729*(parent+4null)/2. Base domain and pair census overhead reported separately.',fresh_gate_allowed=passed,Eye_unopened=True,no_complete_global_selection=True))
 clock('stage2_complete',passed=passed,completion_share=rate,price_seconds=price);checkpoint('stage2 synthetic power pruning and frozen180leaf price')
if __name__=='__main__':
 if len(sys.argv)>2:globals()[sys.argv[1]](int(sys.argv[2]))
 else:globals()[sys.argv[1]]()
