import hashlib,json
from pathlib import Path
base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated')
paths=[base/'confirm_packets.jsonl',base/'confirm_scores.jsonl']
expected=['5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3','8613b50eaf622423e8b4d486bb46cb828900812f21557cde12a2e62e7d6673c5']
for p,h in zip(paths,expected):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h, str(p)
rows=[]
with paths[0].open() as f:
    for l in f:
        q=json.loads(l)
        if q['id']=='TB3': rows.append(q)
# First four in each language by file order; fixed before scoring.
selected=[]
for language in ('en','fi'):
    selected.extend([q for q in rows if q['language']==language][:4])
assert len(selected)==8 and len({q['trial'] for q in selected})==8
out=Path(__file__).parent/'generated'/'saved8.jsonl'
with out.open('x') as f:
    for q in selected:f.write(json.dumps(q,separators=(',',':'))+'\n')
print('saved trials',[(q['trial'],q['language'],q['book']) for q in selected])
