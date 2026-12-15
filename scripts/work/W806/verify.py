"""Small independent check of the four contradictions. No native build needed."""
import csv
import json
import re
import unicodedata
from pathlib import Path

assert __debug__
root = Path(__file__).resolve().parents[3]
data = root / 'data'
proof = json.loads((root / 'results/work/W806/certificate.json').read_text())['sets']
raw = (data / 'reference_texts/kalevala_finnish_pg7000.txt').read_text(encoding='utf-8')
words = re.findall('[A-ZÅÄÖ]+', unicodedata.normalize('NFC', raw).upper())
text = ' '.join(words)
starts = [m.start() for m in re.finditer(r'\b[A-ZÅÄÖ]', text) if m.start()+64<=len(text)]
assert len(text)==539802 and len(starts)==71536
panels = {'east1':[], 'east4':[]}
with (data / 'derived/trigrams.csv').open() as source:
    for row in csv.DictReader(source):
        if row['message'] in panels:
            wire = panels[row['message']]
            assert int(row['index'])==len(wire)
            wire.append(int(row['digits_base5'],5))

for label in ('E1','E4'):
    for first in (1,3):
        case = f'{label}.c{first}'
        row = proof[case][0]
        wire = panels['east'+label[1]][first:first+64]
        active = starts
        counts = []
        assert len(row['events'])==4
        for i,j in row['events']:
            assert 1<=i<j<=64 and wire[i-1]==wire[j-1]
            active = [p for p in active if text[p+i-1]==text[p+j-1]]
            counts.append(len(active))
        assert not active and counts==row['remain']
        print(case,counts)
