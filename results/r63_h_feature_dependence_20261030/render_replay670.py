"""Reproduce the final serialized point-table and Markdown normalization receipt."""
from base670 import *
import ranks670 as R,consumer670 as Q
clock('formatting_fix_before');paths=[D/('MATRICES_'+s.upper()+'.json') for s in SCOPES];before={p.name:sha(p) for p in paths};rs=list(rows(G/'rows670.jsonl'));R.export(rs,D);assert before=={p.name:sha(p) for p in paths};R.export(rs,G/'empty_rebuild');assert Q.verified_artifacts(rs,D)==42
assert (D/'MATRICES.md').read_bytes()==(G/'empty_rebuild/MATRICES.md').read_bytes()
p=D/'PAIRS.md';p.write_text(p.read_text().rstrip()+'\n')
save('FORMATTING_REPLAY.json',dict(status='PASS',bug='F001: renderer left a second newline at EOF in MATRICES.md and PAIRS.md',single_fix='rstrip before one trailing newline; same normalization in independent Markdown consumer',statistical_JSON_sha256_unchanged=before,independent_primary_cohorts=42,canonical_Markdown_replay=True,failed_whitespace_receipt=['MATRICES.md:1117 new blank line at EOF','PAIRS.md:2629 new blank line at EOF'],scientific_rules_unchanged=True))
clock('formatting_fix_checkpoint')
