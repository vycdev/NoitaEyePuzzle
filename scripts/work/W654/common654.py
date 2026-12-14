"""Only the deterministic W640 generator and named compact public inputs."""
import json
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from time import process_time as cpu
import inputs, patterns, solve, trial
from expanded import allmoves

OUT=Path('results/work/W654')
def digest(x):
    return sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()

def save(name,x):
    (OUT/name).write_text(json.dumps(x,separators=(',',':'))+'\n')

def data():
    start=cpu()
    captured={}
    with patch.object(inputs,'save',lambda name,x:captured.update({name:x})):
        inputs.main()
    grids=captured['grids.json']
    assert grids==trial.read(inputs.out/'grids.json')
    rows=patterns.data()
    for i,(p,r) in enumerate(rows,1):
        assert p==grids[i-1] and r==trial.read(trial.R/'scores.json')['rows'][str(i)]
    print('grids',digest(grids),'CPU',cpu()-start,flush=True)
    return rows

def damaged(row,h):
    obs={}
    for j in range(h,len(row)):
        obs.setdefault(tuple(row[:j]+row[j+1:]),[]).append(j)
    return obs

def restore(short,j,t):
    return list(short[:j])+[t]+list(short[j:])

def replace(p,i,row):
    return dict(crib=p['crib'][:i]+[row]+p['crib'][i+1:],glyphs=p['glyphs'])

if __name__=='__main__':
    rows=data()
    for i,(p,r) in enumerate(rows,1):
        moves,status=allmoves(i,r)
        print(i,len(r['offers']),len(moves),status,r['rank'],len(set(sum([row[:30] for row in p['crib']],[]))),len(set(sum(p['crib'],[]))),sum(len(damaged(row,30)) for row in p['crib']))
