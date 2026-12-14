"""Record only the public corpus inputs, seeded deal, and reused source files."""
from pathlib import Path
import hashlib
import json

root=Path(__file__).resolve().parents[3]
paths=[
    'data/derived/messages.json', 'data/derived/trigrams.csv',
    'data/reference_texts/kalevala_english_pg5186.txt',
    'data/reference_texts/kalevala_finnish_pg7000.txt',
    'results/work/W671/deck.json',
    'scripts/work/W709/w709lib.py',
    'scripts/work/W722/load.py', 'scripts/work/W722/phys.py', 'scripts/work/W722/plants.py'
]


def digests():
    out={}
    for path in paths:
        raw=(root/path).read_bytes()
        out[path]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    return out


if __name__=='__main__':
    dest=root/'results/work/W741/inputs.json'
    values=digests()
    if dest.exists():
        assert json.loads(dest.read_bytes())==values
    else:
        dest.write_text(json.dumps(values,indent=2)+'\n')
