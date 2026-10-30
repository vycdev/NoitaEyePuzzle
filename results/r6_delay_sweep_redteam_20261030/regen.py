"""Seed-regenerate chosen original jobs into a new, exclusive owned directory."""
import datetime,json,os,pathlib,subprocess,sys,time
from audit import OLD,loadlines
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';mode=sys.argv[1]
trials=json.loads((D/('PILOT_FULL_CHECKPOINT.json' if mode=='pilot' else 'MAIN_COVERAGE.json')).read_text())['blocks' if mode=='pilot' else 'regeneration_trials']
if mode=='pilot':trials=[trials[0],trials[4]]
original=loadlines(OLD/'generated/main/packets.jsonl');jobs=json.loads((OLD/'generated/main/jobs.json').read_text());jobs=[j for j in jobs if j['trial'] in trials];assert len(jobs)==6*len(trials)
target=G/('seed_replay_'+mode);target.mkdir();(target/'jobs.json').write_text(json.dumps(jobs)+'\n')
env=os.environ.copy();env.update(EDIT_NAMESPACE='654000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1')
t=time.monotonic();deadline=datetime.datetime.fromisoformat(os.environ.get('STEP677_DEADLINE','2026-10-30T13:54:12+00:00')).timestamp();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'generator.cjs'),str(target/'jobs.json'),str(target/'packets.jsonl'),str(deadline)],env=env,cwd=D.parents[1],check=True,timeout=max(1,deadline-time.time()));seconds=time.monotonic()-t
actual=loadlines(target/'packets.jsonl');ref=[p for p in original if p['trial'] in trials];assert actual==ref
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','trials':trials,'packets':len(actual),'seconds':seconds,'comparison':'complete packet including source, key, actions, ciphertext and maps'};(D/(mode.upper()+'_REGEN_CHECKPOINT.json')).write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
