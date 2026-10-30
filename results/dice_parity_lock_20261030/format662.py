"""The single permitted prototype JSON whitespace compaction; no numeric edits."""
from common662 import *
p=P/'PROTOTYPES.json';original=p.read_bytes();data=json.loads(original)
if len(original)<1000000 and (G/'pre_reference_PROTOTYPES.pretty.json').exists():original=(G/'pre_reference_PROTOTYPES.pretty.json').read_bytes()
assert json.loads(original)==data
(G/'pre_reference_PROTOTYPES.pretty.json').write_bytes(original)
p.write_text(json.dumps(data,sort_keys=True,separators=(',',':'))+'\n');assert json.loads(p.read_text())==data
save(P/'FORMATTING_REPAIR.json',dict(number=1,kind='JSON whitespace-only compaction for artifact budget',original_sha256=hashlib.sha256(original).hexdigest(),compact_sha256=sha(p),original_bytes=len(original),compact_bytes=p.stat().st_size,numeric_values_identical=True,original_preserved='generated/pre_reference_PROTOTYPES.pretty.json',logic_repairs=1,formatting_repairs=1))
