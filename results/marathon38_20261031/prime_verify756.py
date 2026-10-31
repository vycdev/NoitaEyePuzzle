import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from physical756 import *
clock('prime_independent_replay_before');words=chars=0
for p in stream(G/'prime_packets.jsonl'):chars+=verify(p);words+=len(p['pt'])
assert words==16896 and chars==152064
save('PRIME_INDEPENDENT_REPLAY.json',dict(status='PASS',words=words,characters=chars,N=[7,11,17],A=2,encoder='JavaScript forward deck',independent='Python inverse label locations',timing='Post-menu validation; same original prime keys/words, no law changes'))
clock('prime_independent_replay_checkpoint')
