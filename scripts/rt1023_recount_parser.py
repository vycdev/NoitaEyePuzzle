"""Parse the task's plain puzzle packets for separate recounts and controls."""
from pathlib import Path
def parse_ours(p):
    it=iter(Path(p).read_text().split());n,a,m=int(next(it)),int(next(it)),int(next(it))
    cap=float(next(it));limit,en,mode,bands=[int(next(it)) for _ in range(4)]
    domains=[[int(next(it)) for _ in range(int(next(it)))] for _ in range(2)]
    q=[int(next(it)) for _ in range(n)];ct=[];cr=[]
    for j in range(m):
        ll,kk=int(next(it)),int(next(it));ct.append([int(next(it)) for _ in range(ll)]);cr.append([int(next(it)) for _ in range(kk)])
    assert list(it)==[]
    return {'n':n,'a':a,'ct':ct,'cr':cr,'mode':mode,'cap':cap,'domains':[domains[0],domains[1],[0],[0]],'q':q}
