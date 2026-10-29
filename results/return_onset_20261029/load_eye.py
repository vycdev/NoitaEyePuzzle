"""Reproduction adapter for the expressly authorized frozen Eye recount only."""
from common import *
assert (OUT/'PROTOCOL.json').exists()
assert not (GEN/'sole_eye_input.json').exists(), 'Preserve the sole-read cache'
assert hashlib.sha256(read(OUT/'PROTOCOL.json')).hexdigest()==(OUT/'PROTOCOL.sha256').read_text().strip()
clock('Stage0 before sole Eye input read')
x=obj(ROOT/'data/derived/messages.json')
(GEN/'sole_eye_input.json').write_text(json.dumps(x))
