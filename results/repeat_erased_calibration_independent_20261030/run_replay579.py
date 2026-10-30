from study579 import *
clock('physical_replay_before')
results={}
for name in ('calibration','pilot'):
 r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'replay579.cjs'),str(G/name/'packets.jsonl')],capture_output=True,text=True,check=True)
 results[name]=json.loads(r.stdout)
dump(P/'PHYSICAL_REPLAY.json',results)
clock('physical_replay_checkpoint')
