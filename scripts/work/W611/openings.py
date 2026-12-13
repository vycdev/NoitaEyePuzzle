"""Head-independence certificate for a sealed abstention. No key search."""
import csv
import json
from pathlib import Path
from hashlib import sha256

root = Path(__file__).resolve().parents[3]
out = root/'results/work/W611'
ticket = (out/'ticket.json').read_bytes()
assert sha256(ticket).hexdigest()==json.loads((out/'seal.json').read_bytes())['sha256']
result = json.loads(ticket)
assert result['offer'] is None and result['winners']==[[9,3,h] for h in range(29)]
with (root/'data/derived/trigrams.csv').open() as f:
    rows = list(csv.DictReader(f))
chart = sorted({int(r['value']) for r in rows if int(r['index'])>0})
assert len(chart)==83
for name in dict.fromkeys(r['message'] for r in rows):
    ranks = {int(r['index'])-1:chart.index(int(r['value'])) for r in rows
             if r['message']==name and 1<=int(r['index'])<=4}
    assert ranks[0]==66
    moved = {}
    witness = []
    for t in (1,2,3):
        z = (ranks[t]-int(ranks[t]>ranks[t-1])-17*t)%82
        x = moved.get(z,z)
        if x>=29:
            witness.append((t,x))
            break
        y = (9*x+3)%82
        other = next(i for i in range(82) if moved.get(i,i)==y)
        moved[z],moved[other] = y,x
    print(name,witness)
