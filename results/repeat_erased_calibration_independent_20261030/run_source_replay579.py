from study579 import *
clock('source_replay_before')
env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(M),EDIT_NAMESPACE='579000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'source_replay579.cjs'),str(G/'calibration/packets.jsonl'),str(G/'pilot/packets.jsonl')],env=env,stdout=subprocess.PIPE,text=True,check=True)
dump(P/'SOURCE_REPLAY.json',json.loads(r.stdout));clock('source_replay_checkpoint')
