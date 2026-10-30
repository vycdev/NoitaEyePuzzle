import json,os,pathlib,subprocess,time
D=pathlib.Path(__file__).resolve().parent;SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main'); G=D/'generated'/'replay'
r=json.loads((D/'PILOT.json').read_text()); trials=[]
for lang in ('en','fi'):
 trials.extend([x['trial'] for x in r['groups_values'] if x['id']=='K0' and x['language']==lang][:4])
jobs=[x for x in json.loads((SRC/'jobs.json').read_text()) if x['trial'] in trials and x['id'] in ('K0','R_6_3')]
(G/'jobs.json').write_text(json.dumps(jobs));env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(G/'public'),EDIT_NAMESPACE='644000000',UV_THREADPOOL_SIZE='1',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'worker621.cjs'),str(G/'jobs.json'),str(G/'packets.jsonl'),str(time.time()+300)],env=env,cwd=G,check=True)
a={}
with (SRC/'packets.jsonl').open() as f:
 for l in f:
  q=json.loads(l)
  if q['trial'] in trials and q['id'] in ('K0','R_6_3','R_6_3_NULL'):a[q['trial'],q['id']]=q
with (G/'packets.jsonl').open() as f:
 for line in f:
  q=json.loads(line);assert q==a.pop((q['trial'],q['id']))
assert not a
(D/'REPLAY.json').write_text(json.dumps({'status':'PASS','trials':trials,'objects':24,'seconds':time.monotonic()-t,'mode':'regenerated full objects from original seeds'},indent=2)+'\n')
print('PASS 8 seed-regenerated blocks, 24 full objects')
