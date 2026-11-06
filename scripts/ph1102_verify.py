"""Independent scalar recount, deterministic seed replay and preservation."""
from ph1102_common import *
from ph1102_independent import physical,brute
from ph1102_stream import header,witnesses as stream_witnesses
# Pure checker and independent matching counter; no production model/census import.
defs(ROOT/'scripts/m87_1091_recount.py',{'replay_witness','independent_count'},globals())
def candidate(m,ct,T):
 d={y:set(range(m['n'])) for row in ct for y in row}
 for b,row in enumerate(ct):
  for t,y in enumerate(row):d[y].intersection_update(T[b][t])
 return d

def replay():
 clock('stage5_seed_replay_before');controls=read(R/'CONTROLS1102.json');rows=[]
 for fi,row in enumerate(controls['rows']):
  rng=random.Random(1102020000+fi);checks=0
  for k,expected in enumerate(row['reduced']):
   n=7+k//4;fam=row['family'];m=dict(name=f'{fam}_g0_k{k%4}',family=fam,geometry=0,key=k%4,n=n,A=2,bank=[0,2],switches=[3,3,2],late=3,switch=3)
   pt=[[rng.randrange(2) for _ in range(12+b)] for b in range(3)];sig=list(range(n));rng.shuffle(sig);T=physical(m,pt);ct=[[sig[T[b][t][a]] for t,a in enumerate(r)] for b,r in enumerate(pt)];out,keys=brute(m,ct)
   assert len(out)==expected['classes'] and keys==expected['legal_keys'];checks+=1
  for k,expected in enumerate(row['full']):
   stored=read(ROOT/expected['artifact']['path']);key=rng.randrange(512 if fi==0 else 256);pt=[[rng.randrange(27) for _ in range(n)] for n in L];sig=list(range(83));rng.shuffle(sig);assert key==stored['member']['key'] and pt==stored['plaintext'] and sig==stored['naming'];T=physical(stored['member'],pt);ct=[[sig[T[b][t][a]] for t,a in enumerate(r)] for b,r in enumerate(pt)];assert ct==stored['ciphertext'];checks+=1
  rows.append(dict(family=row['family'],checks=checks,seed=1102020000+fi,reduced_exhaustive=10,full_characters=2054))
 write(R/'SEED_REPLAY1102.json',dict(status='PASS',rows=rows,checks=sum(r['checks'] for r in rows),production_model_not_imported=True));clock('stage5_seed_replay_complete')

def recount():
 clock('stage5_recount_before');cat=read(R/'CATALOGUE1102.json');screen=read(G/'catalogue_screen.json');counts=collections.Counter(r['family']+':'+r['status'] for r in screen['rows']);assert dict(counts)==read(R/'SCREEN1102.json')['counts'];members=read(ROOT/cat['members']['path']);assert len(members)==cat['member_counts'].get('PHASE_AFTER_FORK',0)+cat['member_counts'].get('EARLY_FIXED_BOUNDARY_SWAP',0)
 packets={};saved={};cores={}
 if (R/'EYE_UNARY1102.json').exists():
  ur=read(R/'EYE_UNARY1102.json');seal=read(R/'EYE_NULL_INPUT_SEAL1102.json');packets['Eye']=read(ROOT/seal['parent']['path'])['ciphertext']
  for row in seal['nulls']:packets['null'+str(row['i'])]=read(ROOT/row['input']['path'])['ciphertext']
  for row in ur['results']:saved[row['packet']]={r['member']:r for r in read(ROOT/row['domains']['path'])['rows']}
  cores={r['member']['name']:r['certificate'] for r in read(ROOT/ur['dead_cores']['path'])['rows']}
  # Independent strict-null preservation, without the production null generator.
  parent=packets['Eye']
  for row in seal['nulls']:
   ct=packets['null'+str(row['i'])];c=read(ROOT/row['certificate']['path']);assert all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,ct));assert all(parent[b][t]==ct[b][t] for b,ts in enumerate(c['fixed_positions']) for t in ts);assert pattern(sum(parent,[]))!=pattern(sum(ct,[]));assert sum(a!=b for a,b in zip(sum(parent,[]),sum(ct,[])))==c['changes']>=30;assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE);assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK;assert not any(a==b for r in ct for a,b in zip(r,r[1:]))
 calls=collections.defaultdict(list);pilot_cts={}
 pilot=read(R/'PRICE_PILOT1102.json')
 for p in pilot['cases']:
  c=screen['exposed'][p['case']];true=next(e['member'] for e in members if e['member']['name']==p['true_member']);tt=physical(true,c['plaintext']);pilot_cts[p['family'],p['case']]=[[c['naming'][tt[b][t][a]] for t,a in enumerate(row)] for b,row in enumerate(c['plaintext'])]
  for r in read(ROOT/p['result']['member_calls']['path']):calls[r['member']['name']].append((p,r))
 witness_chars=0;witnesses=0;domains=0;core_count=0;removals=0;matched=0;table_count=0;open_counts=collections.Counter();raw_emitted_classes=0
 for j,ent in enumerate(members):
  m=ent['member'];T=physical(m,[[0]*n for n in L]);assert hashlib.sha256(canon(T).encode()).hexdigest()==ent['table_sha256'];table_count+=1
  assert all(not set(a)&set(b) for body in T for a,b in zip(body,body[1:]))
  for name,ct in packets.items():
   d=candidate(m,ct,T);expect=saved[name][m['name']];assert {str(y):hex(sum(1<<x for x in ds)) for y,ds in sorted(d.items())}==expect['domains'];assert all(d.values())==expect['open'];domains+=1
   if all(d.values()):open_counts[name]+=1
  if m['name'] in cores:
   c=cores[m['name']];coords=[(f['body'],f['offset']) for f in c['facts']];assert all(packets['Eye'][b][t]==c['glyph'] for b,t in coords)
   assert not [x for x in range(83) if all(x in T[b][t] for b,t in coords)];core_count+=1
   for r in c['removal_witnesses']:
    other=[p for p in coords if list(p)!=r['removed']];assert all(r['sat_site'] in T[b][t] for b,t in other);removals+=1
  for p,r in calls[m['name']]:
   if 'output' not in r:continue
   # Pilot ciphertext regenerated only from exposed synthetic source + member.
   ct=pilot_cts[p['family'],p['case']];o=header(ROOT/r['output']['path']);raw_emitted_classes+=o['classes'];ds=candidate(m,ct,T);assert {str(y):sorted(v) for y,v in ds.items()}==o['initial_domains']
   count=independent_count(m,ct,T,cap=5) if all(ds.values()) else dict(status='EXACT',classes=0)
   if r['status']=='COMPLETE' and count['status']=='EXACT':assert count['classes']==o['classes'];matched+=1
  if j%256==0:print('RECOUNT',j,len(members),flush=True)
 @lru_cache(maxsize=32)
 def union_table(m_json):return physical(json.loads(m_json),[[0]*n for n in L])
 for p in pilot['cases']:
  ct=pilot_cts[p['family'],p['case']];count=0
  for w in stream_witnesses(ROOT/p['result']['union']['path']):
   m=w['member'];T=union_table(canon(m));witness_chars+=replay_witness(m,ct,w,T);witnesses+=1;count+=1
  assert count==p['result']['legal_classes'];print('UNION_REPLAY',p['family'],p['case'],count,flush=True)
 if packets:assert all(open_counts[r['packet']]==r['open'] for r in ur['results'])
 write(R/'RECOUNT1102.json',dict(status='PASS',candidate_rows=len(screen['rows']),candidate_counts=dict(counts),complete_tables=table_count,Eye_null_domain_dictionaries=domains,open_counts=dict(open_counts),deletion_minimal_cores=core_count,scalar_removal_witnesses=removals,pilot_canonical_union_witnesses=witnesses,pilot_raw_member_emitted_classes=raw_emitted_classes,pilot_reencrypted_characters=witness_chars,pilot_independent_matching_counts=matched,production_decoder_not_imported=True,Eye_naming_searches=0))
 clock('stage5_recount_complete',tables=table_count,domains=domains,cores=core_count,witnesses=witnesses)

def preserve():
 old=read(R/'PINS1102.json');rows=[]
 for p in old['files']:
  assert sha(ROOT/p['path'])==p['sha256'],p['path'];rows.append(p)
 assert sha(ROOT/old['selector_table']['path'])==old['selector_table']['sha256']
 for p in read(R/'DECODER_SEAL1102.json')['files']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
 write(R/'PRESERVATION1102.json',dict(status='PASS',files=len(rows)+1,AGENTS_unchanged=True,historical_code_and_receipts_unchanged=True))

def manifest():
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/tmp/' not in str(p) and '/cache/' not in str(p)]
 parts=[]
 for i in range(0,len(files),800):
  q=R/f'GENERATED_MANIFEST1102_PART{i//800:02d}.json';write(q,dict(files=files[i:i+800]));parts.append(pin(q))
 write(R/'GENERATED_MANIFEST1102.json',dict(parts=parts,files=len(files),bytes=sum(p['bytes'] for p in files),owned_root=str(G.relative_to(ROOT)),regenerate=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/ph1102_stage0.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ph1102_selector.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ph1102_catalogue.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ph1102_resume.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ph1102_seal.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ph1102_unary.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ph1102_verify.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ph1102_theory.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ph1102_finish.py'],qualification='Stages have one-shot access guards and historical committed metadata. Commands document dependency order; do not overwrite frozen results or rerun Eye searches. DependenciesPython3.12,numpy,clang++,git,z3onlyforF2existencewitness. All seeds in compact protocols; bulk ignored locally.',raw_source_downloads=0 if not (G/'books').exists() else len(list((G/'books').glob('PG*.raw.txt')))))
if __name__=='__main__':
 replay();recount();preserve();manifest()
