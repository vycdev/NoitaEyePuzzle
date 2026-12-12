import json
from time import perf_counter
import subprocess
from columns import BANKS, MODES, plants, t


def stream():
    for bank in BANKS:
        yield [len(bank),*bank]
    for x,mode,a,b,s,p in plants():
        for row in x:
            yield [len(row),*row]
        yield [MODES.index(mode),a,b,s]
    for row in t.base558.packet()[2]:
        yield [len(row),*row]


start = perf_counter()
data = '\n'.join(' '.join(map(str,row)) for row in stream())+'\n'
out = subprocess.check_output(['generated/work_W564/verify'],input=data,text=True)
ref = json.loads((t.DEST/'columns.json').read_text())['metrics']
assert len(out.splitlines()) == 4
for m,line in zip(MODES,out.splitlines()):
    counts, signed = ref[m]
    assert list(map(int,line.split()))==sum(counts+sum(signed,[]),[]), (m,line,counts,signed)
print('Independent check passed',perf_counter()-start)
