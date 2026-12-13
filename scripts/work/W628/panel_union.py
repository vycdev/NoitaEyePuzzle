from verify_flex import *

from frontier import partitions

def allgroups(frame,x):
    data=json.loads((OUT/(frame+'_exact.json')).read_text())['costs']
    k=max(events(x)[1])[0]
    return {m:events([x[i] for i in bits(m)])[0] for m in range(1,512) if data[str(m)]['lo']<=k}

def options(graphs):
    for p in partitions(list(range(9))):
        masks=[sum(1<<j for j in c) for c in p]
        if all(m in graphs for m in masks):yield masks
