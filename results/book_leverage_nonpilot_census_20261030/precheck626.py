import json,hashlib,pathlib,datetime,collections
P=pathlib.Path(__file__).resolve().parent
paths={
'515_jobs':'/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main/jobs.json',
'515_packets':'/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main/raw.jsonl',
'570_jobs':'results/lf4_k0_fresh_replication_20261030/generated/main_jobs.json',
'570_pilot_jobs':'results/lf4_k0_fresh_replication_20261030/generated/pilot_jobs.json',
'570_k0':'results/lf4_k0_fresh_replication_20261030/generated/k0_main.jsonl',
'570_lf':'results/lf4_k0_fresh_replication_20261030/generated/lf_main.jsonl',
'582_jobs':'/Users/vycdev/code/NoitaEyePuzzle/results/queued_reader_tape_grid_20261030/generated/main/jobs.json',
'582_packets':'/Users/vycdev/code/NoitaEyePuzzle/results/queued_reader_tape_grid_20261030/generated/main/packets.jsonl',
'605_precheck':'/Users/vycdev/code/NoitaEyePuzzle-lane10/results/book_leverage_saved_cohorts_20261030/PRECHECK.json',
'515_supplement':'/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/SUPPLEMENT.json'}
def lines(p):
 with open(p) as f:return [json.loads(s) for s in f if s.strip()]
def identity(x):
 b=x['book']; assert isinstance(b,dict) and b['language']==x['language'];return (x['trial'],x['language'],str(b['id']))
pins={}
for k,p in paths.items():
 b=pathlib.Path(p).read_bytes();pins[k]={'path':str(pathlib.Path(p).resolve()),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
old=json.load(open(paths['605_precheck'])); expected=old['pins']
for v in pins.values():
 if v['path'] in expected: assert {k:v[k] for k in ('bytes','sha256')}==expected[v['path']]
pilot={x['trial'] for x in json.load(open(paths['570_pilot_jobs']))}; assert pilot==set(old['570']['K0']['pilot_trials']) and len(pilot)==8
jobs515=json.load(open(paths['515_jobs']));j570=json.load(open(paths['570_jobs']));j582=json.load(open(paths['582_jobs']))
sets={('515','K0'):lines(paths['515_packets']),('570','K0'):lines(paths['570_k0']),('570','LF4_TC6'):lines(paths['570_lf'])}
families=['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3']
pack=lines(paths['582_packets'])
for f in families:sets['582',f]=[x for x in pack if x['id']==f and not x['control']]
assert {(x['id'],x['trial']) for x in j582}=={(f,x['trial']) for f in families for x in sets['582',f]}
assert len(sets['515','K0'])==384 and all(len(sets['570',f])==56 for f in ('K0','LF4_TC6')) and all(len(sets['582',f])==64 for f in families)
assert {x['trial'] for x in sets['515','K0']}=={x['trial'] for x in jobs515}
assert {x['trial'] for x in sets['570','K0']}=={x['trial'] for x in j570} and not pilot.intersection(x['trial'] for x in j570)
for study in ('570','582'):
 fs=['K0','LF4_TC6'] if study=='570' else families
 ref={identity(x) for x in sets[study,fs[0]]}
 for f in fs: assert len({identity(x) for x in sets[study,f]})==len(sets[study,f]) and {identity(x) for x in sets[study,f]}==ref
for (study,f),xs in sets.items():
 assert len({x['trial'] for x in xs})==len(xs)
counts={f'{s}:{f}':dict(sorted(collections.Counter(f"{x['language']}:{x['book']['id']}" for x in xs).items())) for (s,f),xs in sets.items()}
print(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','pins':pins,'counts':counts,'pilot_ids':sorted(pilot),'population':{f'{s}:{f}':len(v) for (s,f),v in sets.items()},'total':sum(map(len,sets.values()))},indent=2))
