import json
from detector_oracle import detect
p=[json.loads(x) for x in open('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029/generated/pilot_packets.jsonl')][:16]
r=[json.loads(x) for x in open('generated/pilot8_v2.jsonl')]
for a,b in zip(p,r):assert detect(a['S'])==b['detected']
print(json.dumps({'status':'PASS','packets':len(r),'detector':'independent bijection scan'}))
