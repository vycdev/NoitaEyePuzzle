from study579 import *
clock('detector_comparison_before')
r=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'compare579.cjs'),str(G/'calibration/packets.jsonl'),str(G/'pilot/packets.jsonl')],stdout=subprocess.PIPE,text=True,check=True)
dump(P/'COMPARISON.json',json.loads(r.stdout))
clock('detector_comparison_checkpoint')
