"""Second partition search directly on each complete saved menu."""
from verify import load, check_padding, native_cuts
from common import *

def solve(free):
    start=time.monotonic()
    key=f'arm{free}'
    p=BULK/key
    data=load(key)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==data['sha']
    # Unit weights and maximum five do not remove any row. This is simply
    # a search over the entire verified catalog, with 27 slots.
    params=' '.join(map(str,[5,595,20000]+[1]*83))
    result=subprocess.check_output([BULK/'pack',p,'27'],input=params.encode()).decode().splitlines()
    status,nodes,kept=map(int,result[0].split())
    assert kept==sum(data['sizes'].values())
    assert status==free
    out=dict(nodes=nodes,columns=kept,status=status)
    if status:
        cover=[list(map(int,r.split())) for r in result[1:]]
        padding=verify(csv_bodies(),cover,True)
        check_padding(physical_bodies(),cover,padding)
        assert all(all(row) for row in native_cuts(csv_bodies(),cover))
        out.update(cover=cover,padded=padding)
    out['seconds']=time.monotonic()-start
    print(key,nodes,kept,status,out['seconds'],flush=True)
    return out

if __name__=='__main__':save('catalog_cover',[solve(free) for free in (0,1)])
