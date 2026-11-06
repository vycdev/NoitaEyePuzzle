"""Recount sealed results, independent physical replay and exact seed replay."""
from dd1104_common import *

def physical_encode(m,text,naming,h):
 rows=[]
 for body in text:
  cards=list(naming);row=[]
  for a in body:
   row.append(cards[m['bank'][a]]);previous=cards;cards=[previous[s]for s in m['actions'][h[a]]]
  rows.append(row)
 return rows

def hmap(m,seed=0):
 return [random.Random(seed+77+a).randrange(2)for a in range(m['A'])]if m['rule']=='unknown'else[a%2 for a in range(m['A'])]

def signature(d):return {k:v for k,v in d.items()if k!='seconds'}

def synthetic_replay():
 clock('stage5_seed_replay_before');control=read(R/'DOMAIN_CONTROLS1104.json');rows=[];chars=0
 for z in control['reduced']:
  if 'artifact'not in z:continue
  x=read(ROOT/z['artifact']['path']);m=x['recipe'];rng=random.Random(x['seed']);sigma=list(range(m['n']));rng.shuffle(sigma);pt=[[0,1]+[rng.randrange(3)for _ in range(15+b)]for b in range(3)];h=hmap(m)
  assert sigma==x['plant']['naming']and pt==x['plant']['text']and h==x['plant']['classmap'];assert physical_encode(m,pt,sigma,h)==x['ciphertext']
  for w in x['witnesses']:assert physical_encode(m,w['text'],w['naming'],w['classmap'])==x['ciphertext'];chars+=sum(map(len,w['text']))
  rows.append(dict(kind='reduced',recipe=m['name'],n=m['n'],seed=x['seed'],all_legal_witnesses_reencrypted=len(x['witnesses'])))
 for z in control['full']:
  x=read(ROOT/z['artifact']['path']);m=x['recipe'];rng=random.Random(x['seed']);sigma=list(range(83));rng.shuffle(sigma);pt=[[rng.randrange(27)for _ in range(n)]for n in L];pt=[pt[0][:2]+r[2:]for r in pt];h=hmap(m,x['seed'])
  assert pt==x['plaintext']and sigma==x['naming']and h==x['classmap'];assert physical_encode(m,pt,sigma,h)==x['ciphertext'];chars+=sum(map(len,pt));rows.append(dict(kind='full',recipe=m['name'],seed=x['seed'],exact=True))
 # Pinned source assembly is replayed literally, encryption independently.
 from dd1104_source import source_join,make_null
 for i in range(4):
  x=read(G/f'answers/pilot{i}.json');m=x['recipe'];seed=x.get('seed',1089010200+i);book=x.get('book');corpus=G/f'books/A27_{book}.txt'
  if not corpus.exists():corpus=ROOT/f'generated/op1099/books/A27_{book}.txt'
  assert corpus.exists();h=hmap(m,seed);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma);pt,prov,copies=source_join(m,seed,corpus.read_text(),h)
  assert pt==x['plaintext']and sigma==x['naming']and h==x['classmap'];assert canon(prov)==canon(x['provenance'])and canon(copies)==canon(x['copies']);ct=physical_encode(m,pt,sigma,h);assert ct==x['ciphertext'];assert ct==read(G/f'inputs/pilot{i}_plant.json')['ciphertext'];chars+=sum(map(len,pt))
  child,cert=make_null(m,ct,seed+1000,truth=None);assert child==read(G/f'inputs/pilot{i}_null.json')['ciphertext']
  if i>=2:assert canon(cert)==canon(read(G/f'inputs/pilot{i}_null_certificate.json'))
  rows.append(dict(kind='exposed_source_and_strict_null',case=i,recipe=m['name'],seed=seed,exact=True,source_book=book,source_replay='unchanged pinned source assembly; independent physical encryption'))
 write(R/'SEED_REPLAY1104.json',dict(status='PASS',rows=rows,independent_physical_characters=chars,all_controls_and_four_exposed_plants=True,strict_synthetic_nulls=4,source_and_key_seeds_exact=True));clock('stage5_seed_replay_complete',characters=chars)

def recount():
 clock('stage5_recount_before');pilot=read(R/'PILOT1104.json');sample=read(R/'DOMAIN1104.json')['stage2_sample'];count=0;emitted=0;complete=0;seconds={};verified=[]
 for i in range(2):
  for z in read(R/f'LEAF_SEAL{i}_1104.json')['rows']:
   p=ROOT/z['output']['path'];assert sha(p)==z['output']['sha256'];o=read(p);calls=o['calls'];assert [c['pair']for c in calls[:180]]==sample;times=[]
   for j,c in enumerate(calls):
    p=ROOT/c['output']['path'];assert sha(p)==c['output']['sha256'];q=read(p);assert q['status']==c['status']and len(q['witnesses'])==c['classes'];assert c['status']in ['COMPLETE','UNRESOLVED_TIME','UNRESOLVED_STORAGE'];count+=1;emitted+=len(q['witnesses'])
    if j<180:complete+=q['status']=='COMPLETE';times.append(q['seconds'])
    for w in q['witnesses']:
     x=read(G/f'inputs/pilot{i}_{z["kind"]}.json');assert physical_encode(x['recipe'],w['text'],w['naming'],w['classmap'])==x['ciphertext']
   seconds[i,z['kind']]=sum(times)/180;verified.append(dict(case=i,kind=z['kind'],calls=len(calls),random_complete=sum(c['status']=='COMPLETE'for c in calls[:180])))
 price=729*(max(seconds[i,'plant']for i in range(2))+4*max(seconds[i,'null']for i in range(2)))/2;assert price==pilot['one_parent_four_null_729trees_two_workers_seconds'];assert complete/720==pilot['sampled_completion_share']
 pruning=[]
 for i in range(2):
  for z in read(R/f'PRUNE{i}_1104.json')['rows']:
   p=ROOT/z['artifact']['path'];assert sha(p)==z['artifact']['sha256'];o=read(p);assert len(o['pairs'])==z['pairs_survive'];assert len(o['nine_paths'])==128;assert sum(q['status']=='EMPTY'for q in o['nine_paths'])==z['nine_paths_excluded'];assert len({tuple(q)for q in o['pairs']})==len(o['pairs']);
   if z['kind']=='plant':assert len(o['calls'])==729 and read(G/f'answers/pilot{i}.json')['plaintext'][0][:2]in o['pairs']
   # Every excluded first-two pair excludes all27^7completions rigorously.
   upper=(128+1.96**2/2+1.96*math.sqrt(1.96**2/4))/(128+1.96**2) # Wilson upper for0/128retained
   retained_upper=1.96**2/(128+1.96**2)
   pruning.append(dict(case=i,kind=z['kind'],exact_two_pair_excluded=z['pairs_excluded'],nine_paths_excluded_lower_bound_share=z['pair_excluded_share'],nine_uniform_sample_excluded=z['nine_paths_excluded'],nine_uniform_sample_count=128,retained_Wilson95_upper_share=retained_upper,not_a_universal_zero_survivor_claim=True))
 pins=read(R/'PINS1104.json');files=pins['files']+[pins['owner_file']];preservation=[]
 for p in files:assert sha(ROOT/p['path'])==p['sha256'];preservation.append(dict(path=p['path'],unchanged=True))
 for p in read(R/'PILOT_INPUT_SEAL1104.json')['preserved_prior_inputs']:assert sha(ROOT/p['path'])==p['sha256'];preservation.append(dict(path=p['path'],unchanged=True))
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
 f=read(R/'DOMAIN1104.json')
 for p in f['implementation']+[f['domain_binary']]:assert sha(ROOT/p['path'])==p['sha256']
 write(R/'RECOUNT1104.json',dict(status='PASS',leaf_calls=count,random_leaf_calls=720,complete_random_calls=complete,emitted_witnesses=emitted,rows=verified,price_seconds=price,pruning=pruning,CP_caps='Sealed statuses recounted,not independently rerun;none recast asEMPTY.',Eye='No Eye naming or selector call;legality core replay is a separateStage3helper.'))
 write(R/'PRESERVATION1104.json',dict(status='PASS',files=preservation,owner_rule_unchanged=True,frozen_domain_unchanged=True,op1099_ot1096_read_only=True));clock('stage5_recount_complete',calls=count,complete_random=complete)

if __name__=='__main__':globals()[sys.argv[1]]()
