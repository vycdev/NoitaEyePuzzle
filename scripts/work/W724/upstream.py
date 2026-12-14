import csv
from pathlib import Path
import subprocess

g=Path('generated/work_W724')
order='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
rows={p:[] for p in order}
with Path('data/derived/trigrams.csv').open() as f:
    for row in csv.DictReader(f):
        p=rows[row['message']]
        assert len(p)==int(row['index'])
        a,b,c=row['digits_base5']
        p.append(25*int(a)+5*int(b)+int(c))
data=''.join(' '.join(map(str,[len(rows[p]),*rows[p]]))+'\n' for p in order)
with (g/'upstream.log').open('w') as f:
    subprocess.run([g/'upstream','265'],text=True,input=data,stdout=f,check=True)
