"""Canonical-JSON metadata comparison for the frozen independent replay.

The constructor's tuple run records serialize to JSON arrays. Compare the
whole serialized object, including ciphertext, without changing generation.
"""
from em1170_common import *
import em1170_inputs as inputs
import em1170_replay as replay
original=inputs.parent_null
def canonical_parent_null(*args,**kwargs):
 return json.loads(json.dumps(original(*args,**kwargs),sort_keys=True,allow_nan=False))
inputs.parent_null=canonical_parent_null
if __name__=='__main__':
 replay.main();out=read(R/'REPLAY1170.json');out.update(metadata_comparison='Full parent-null object compared after JSON tuple/list normalization. Ciphertext and all certificates must still match exactly.',verifier=pin(Path(__file__)),frozen_verifier=pin(ROOT/'scripts/em1170_replay.py'));write(R/'REPLAY1170.json',out)
