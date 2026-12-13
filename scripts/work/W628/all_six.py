"""One fixed-budget local start on every six-table partition still open."""
from local import *
from restrict import valid

def sweep(frame,base):
    f=Mover(frame)
    bans=[tuple(map(int,m.split(','))) for m in json.loads((OUT/f'{frame}_joint.json').read_text())['bans']]
    for p in valid(options(f.groups),bans):
        if len(p)!=6:continue
        masks=[m for m in p if size(m)>1]
        if f.run(masks,60000,8,TMP/f'{frame}_move_{base}.json'):return

if __name__=='__main__':
    for frame,base in [('body','3_136'),('payload','9_6')]:sweep(frame,base)
