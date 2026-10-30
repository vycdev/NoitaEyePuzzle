import os,pathlib,datetime,time,json,subprocess
D=pathlib.Path('results/r63_english_outlier_leverage_redteam_20261030');G=D/'generated';origin=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main');ids=set(json.load(open(D/'SELECTION.json'))['seed_trials']);original={}
for line in open(origin/'packets.jsonl'):
 p=json.loads(line)
 if p['trial'] in ids and p['id'] in ('R_6_3','K0','R_6_3_NULL'):original[p['trial'],p['id']]=p
assert len(original)==24
jobs=json.load(open(origin/'jobs.json'));chosen=[q for q in jobs if q['trial'] in ids and q['id'] in ('R_6_3','K0')];assert len(chosen)==16
sd=G/'mirror/seed_replay_fixed';sd.mkdir(exist_ok=False);(sd/'jobs.json').write_text(json.dumps(chosen,separators=(',',':')))
env=os.environ.copy();env.update(EDIT_NAMESPACE='644000000',NOITA_DATA_ROOT=str((G/'mirror/public').resolve()),TMPDIR=str(G.resolve()),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
t=time.monotonic();p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'mirror/worker621.cjs'),str((sd/'jobs.json').resolve()),str((sd/'packets.jsonl').resolve()),str(int(time.time()+1800))],env=env,capture_output=True,text=True)
if p.returncode:raise RuntimeError(p.stderr)
actual=[json.loads(line) for line in open(sd/'packets.jsonl')];assert len(actual)==24
for x in actual:assert x==original[x['trial'],x['id']],(x['trial'],x['id'])
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','trials':sorted(ids),'balanced_languages':'4 EN / 4 FI','complete_objects':len(actual),'originals':16,'nulls':8,'comparison':'complete parsed objects, including source, keys, canonical passages, ciphertext and history/status metadata','seconds_worker':time.monotonic()-t,'limitations':'Null constraints not separately checked; original rows not independently recounted in this replay.'}
(D/'SEED_REPLAY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
