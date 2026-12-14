"""Cross-check every minimum and first failing row, including the forbidden edit."""
import json
import subprocess
from collections import Counter
from model import OUT,save
from census import BIN

if __name__=='__main__':
    source=json.loads((OUT/'changes.json').read_text())
    reference={row['id']:row['cost'] for row in source['hits']}
    levels=[{},{}]
    for line in subprocess.check_output([BIN/'assignments'],text=True).splitlines():
        if line.startswith('stats'):
            _,count,time=line.split()
            break
        f,i,d,v=map(int,line.split())
        if f:
            assert v<0
        else:
            assert v==reference.get(i,-1) and source['depths'][i]==d
        levels[f][i]=d
    assert len(levels[0])==len(levels[1])==480
    result=dict(leaves=int(count),cpu=float(time),minimum=reference,
                depth=[Counter(d.values()) for d in levels])
    print(result)
    save('assignments',result)
