"""Sizes and digests for W753. Run last. Does not stage files or read other work."""
from hashlib import sha256
from pathlib import Path
import json

scripts=Path("scripts/work/W753")
results=Path("results/work/W753")
bulk=Path("generated/work_W753")
out=results/"inventory.json"


def record(path):
    data=path.read_bytes()
    return [len(data),sha256(data).hexdigest()]


# Input packets produced by the drivers. Executables, progress logs and
# the intermediate regression copies are disposable.
inputs=sorted(bulk.glob("*.in"))
assert len(inputs)==16, "Run the packet generators before recording their digests."
code=sorted(p for p in scripts.iterdir() if p.suffix in {".cpp",".hpp",".py"})
receipts=sorted(p for p in results.iterdir() if p.is_file() and p!=out)
assert all(p.suffix in {".txt",".json"} for p in receipts)
out.write_text(json.dumps({str(p):record(p) for p in inputs+code+receipts},indent=1)+"\n")
sizes=[p.stat().st_size for p in receipts+[out]]
assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
print(len(inputs),len(code),len(sizes),max(sizes),sum(sizes))
