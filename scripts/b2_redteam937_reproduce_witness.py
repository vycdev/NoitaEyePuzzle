"""Regenerate the concrete miss from public frozen books, without ignored 904 data."""
from b2_redteam937_common import *
from b2_redteam937_model import physical
from b2_redteam937_compare import production
import random
t=time.monotonic();e=provision();pt=e.natural(27,345,906800362)['plaintext']
assert digest(pt)=='d7213c28c49b28c6f729eb74b103dbbe71792826c28b8b52a7f2a30f28261630'
rng=random.Random(937040001);k=dict(A=27,w=[rng.randrange(27) for _ in range(6)],mul=rng.randrange(1,83),off=rng.randrange(83));cipher=physical(pt,k);assert physical(cipher,k,True)==pt
features=e.features_v3(pt,27);assert e.accepts_v3(features,e.RULE,27)
off,_,os,_=production(e,cipher,k['w'],False);on,_,ns,_=production(e,cipher,k['w'],True)
assert len(off)==1 and len(on)==0
write(R/'REPLAY_WITNESS.json',dict(label='PRUNE_UNSOUND',key=k,plaintext_sha256=digest(pt),source=dict(book=345,seed=906800362),frozen_final_score=features['score'],production_off=os,production_on=ns,missing_accepted_keys=1,seconds=time.monotonic()-t))
charge('public_seed_standalone_witness_reproduction',time.monotonic()-t)
