"""Print report tables from the primary receipt."""
import json
from pathlib import Path
out=Path('results/work/W498')
main=json.loads((out/'screen.json').read_text())
d=main['details']
print('''
| Sample | Endpoint | All four | Perfect ULDR / URDL / best | Compatible ULDR / URDL / best | Bad edges ULDR / URDL |
|---|---|---:|---|---|---|''')
for key,v in main['obs'].items():
    z=d[key]
    ij=[d['orders'].index(o) for o in ('ULDR','URDL')]
    comp=z['compatible']
    def fmt(a):
        return ' / '.join(map(str,a))
    print('|',key.replace('/',' | '),'|',z['complete'],'|',fmt(v),'|',fmt([comp[i] for i in ij]+[max(comp)]),'|',fmt([z['violations'][i] for i in ij]),'|')
print('''
### Visit ledger

Each cell pair is first/second **body clock** in U,R,D,L column order, including for the late slice. A dash means absent. The two words sort the first and second clocks separately. The last column counts wrong successive edges in the entire stream for ULDR / URDL. Labels are in URDL order. The JSON includes every later visit too.

| Frame | Panel | Labels | U | R | D | L | First | Return | Stream | Wrong |
|---|---|---|---|---|---|---|---|---|---|---|''')
for sample in ('literal0','literal24','local0','local24','late','project0','project24'):
    for k,z in d[sample].items():
        cells=['/'.join(map(str,(z['clocks'][c]+['–','–'])[:2])) for c in 'URDL']
        labels=' '.join(str(z['labels'][c]) for c in 'URDL')
        print('| '+' | '.join([sample,k,labels]+cells+[w or '–' for w in z['seq']]+['/'.join(map(str,z['wrong']))])+' |')
