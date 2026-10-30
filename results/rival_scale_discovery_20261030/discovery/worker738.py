import sys,json
import common555 as c
c.install();c.history()
from sat555 import propose
tag,stem,cap=sys.argv[1:]
packet=json.loads((c.ROOT/f'generated/solver/packet{tag}.input.json').read_text())
out=propose(packet,stem,float(cap),738)
print(json.dumps(dict(tag=tag,complete=out['complete'],classes=len(out['classes']),seconds=out['seconds'])),flush=True)
