"""Clock-independent bulk regeneration from retained owned puzzle inputs.

These entry points never import a historical Eye cache, change a frozen solver,
commit, or push. Run in a separate reproduction checkout to preserve receipts.
"""
from ra1156_common import *
def cribs():
 from ra1156_ladder import cribs as build
 for i in range(2):build(i)
def Eye_controls():
 from ra1156_nulls import make
 from ra1156_eye import random_packet
 raw=(G/'inputs/Eye_0.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA;ct=json.loads(raw)['ciphertext']
 for i in range(4):
  nc,cert=make(ct,1156300000+i);assert nc is not None,cert
  write(G/f'inputs/Eye_parent_null_{i}.json',dict(ciphertext=nc,seed=1156300000+i))
 for i in range(64):
  for cond in [False,True]:write(G/f'inputs/{"opening_conditioned" if cond else "iid"}_{i}.json',dict(ciphertext=random_packet(1156260000+i,cond),seed=1156260000+i))
if __name__=='__main__':globals()[sys.argv[1]]()
