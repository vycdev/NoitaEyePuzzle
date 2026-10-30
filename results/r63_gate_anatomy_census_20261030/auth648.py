#!/usr/bin/env python3
"""Read-only authentication and identity audit of step 632 confirmation files."""
import collections, hashlib, json, pathlib, subprocess, datetime
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
BASE=ROOT/'results/action_strength_dose_v2_20261030'
OUT=pathlib.Path('results/r63_gate_anatomy_census_20261030/AUTHENTICATION.json')

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
manifest={x['path']:x for x in json.loads((BASE/'GENERATED_MANIFEST.json').read_text())['files']}
checked=[]
for name in ('jobs.json','packets.jsonl','scores.jsonl'):
 p=BASE/'generated/confirmation'/name; r=manifest[str(p.relative_to(ROOT))]
 assert p.stat().st_size==r['bytes'] and digest(p)==r['sha256'],name
 checked.append(r)
public=json.loads((BASE/'AUTHENTICATION_PUBLIC_FIXTURE.json').read_text())['files']
for x in public:
 p=ROOT/x['destination']; assert p.stat().st_size==x['bytes'] and digest(p)==x['sha256'],str(p)
tracked=subprocess.check_output(['git','-C',str(ROOT),'ls-tree','-r','--name-only','50a3a0b0','results/action_strength_dose_v2_20261030'],text=True).splitlines()
code=[p for p in tracked if p.endswith(('.py','.cjs','.js'))]
for p in code:
 raw=subprocess.check_output(['git','-C',str(ROOT),'show','50a3a0b0:'+p])
 assert hashlib.sha256(raw).digest()==hashlib.sha256((ROOT/p).read_bytes()).digest(),p
jobs=json.loads((BASE/'generated/confirmation/jobs.json').read_text())
assert len(jobs)==2048 and len({(x['trial'],x['id']) for x in jobs})==2048
jobtrials={x['trial'] for x in jobs}; assert len(jobtrials)==512
wanted=('R_6_3','R_6_3_NULL','K0')
packets={}; scores={}; order=collections.defaultdict(list)
for fn, dest in [('packets.jsonl',packets),('scores.jsonl',scores)]:
 with (BASE/'generated/confirmation'/fn).open() as f:
  for line in f:
   x=json.loads(line)
   if x['id'] not in wanted: continue
   k=(x['trial'],x['id']); assert k not in dest; dest[k]=x
   if fn=='packets.jsonl':order[x['trial']].append(x['id'])
assert len(packets)==len(scores)==1536 and set(packets)==set(scores)
langs=collections.Counter(); books=collections.Counter()
for t in sorted(jobtrials):
 assert order[t]==['K0','R_6_3','R_6_3_NULL'], (t,order[t])
 a,b,n=(packets[t,i] for i in ('K0','R_6_3','R_6_3_NULL'))
 assert all(z['stage']=='confirmation' and z['trial']==t for z in (a,b,n))
 assert not a['control'] and n['control'] and not b['control'] and n['parent_id']=='R_6_3'
 assert a['language']==b['language']==n['language']==a['book']['language']
 assert a['book']==b['book']==n['book'] and a['source_hash']==b['source_hash']==n['source_hash']
 assert a['pt']==b['pt'] and a['key']['deck']==b['key']['deck']
 assert all([len(s) for s in z['S']]==[98,102,117,101,136,123,118,119,113] for z in (a,b,n))
 assert [len(s) for s in a['pt']]==[len(s) for s in a['S']]
 for z in (a,b,n):
  s=scores[t,z['id']]; assert all(s[k]==z[k] for k in ('id','trial','stage','control','book','language'))
 langs[a['language']]+=1; books[(a['language'],a['book']['id'])]+=1
assert langs=={'en':256,'fi':256}
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','input_files':checked,'public_fixture_files_checked':len(public),'tracked_code_files_checked_against_50a3a0b0':len(code),'blocks':len(jobtrials),'carriers':len(packets),'languages':dict(langs),'book_ids_from_packet_metadata_unverified_as_source_list':{str(k):v for k,v in books.items()},'role_order_on_disk':['K0','R_6_3','R_6_3_NULL'],'source_and_initial_deck_paired':True,'scope':'confirmation only; no selection, instrument, pilot or replay data'}
OUT.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2))
