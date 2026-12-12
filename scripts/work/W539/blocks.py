"""Reproduce the two pairing alignments. No starting deck is required."""
from screen import OUT, demands, eyes, it, json, plant, time
import subprocess
import sys


def run(x,m,k,reverse):
    data = [m,k,int(reverse),len(x)]
    for row in x:
        data.extend([len(row),*row])
    start = time.perf_counter()
    output = subprocess.run(['generated/work_W539/blocks'],input=' '.join(map(str,data))+'\n',
                            capture_output=True,text=True,check=True,timeout=610).stdout
    if output.strip()=='TIMEOUT':
        return None
    counts = [list(map(int,line.split())) for line in output.splitlines()]
    assert len(counts)==m
    prev = 1
    for i,(d,pruned,live) in enumerate(counts):
        assert d==i+1 and pruned+live==prev
        prev = live*2
    assert sum(c<<(m-d) for d,c,_ in counts)+counts[-1][-1]==1<<(m-1)
    return dict(seconds=time.perf_counter()-start,counts=counts)


def trim(x,j,m):
    return [row[j:j+2*m] for row in x]


def brute(x,m,k):
    total = 0
    for seq in it.product(('FB','BF'),repeat=m):
        ds = demands(x,''.join(seq))
        total += len({a for a,b,i,t,j in ds if j>=0})<=k
    return total


def main(offset):
    start = time.perf_counter()
    checks = []
    for k in (27,30):
        x,_ = plant(k,'FB',offset)
        y = trim(x,offset,10)
        values = [brute(y,10,b) for b in (3,6,9,12)]
        for b,total in zip((3,6,9,12),values):
            for rev in (0,1):
                assert 2*run(y,10,b,rev)['counts'][-1][-1]==total
        # A supplied FB sequence always remains feasible on longer cuts.
        for rev in (0,1):
            assert run(trim(x,offset,16),16,k,rev)['counts'][-1][-1]>0
        checks.append(values)
    packet = eyes()
    peak,neg = max((sum(len(r)-len(set(r)) for r in trim(packet,j,30)),-j)
                   for j in range(offset,max(map(len,packet))-59,2))
    j = -neg
    assert j==offset
    m = (max(map(len,packet))-j)//2
    print(offset,checks,peak,j,m,flush=True)
    forward = run(trim(packet,j,m),m,30,False)
    stop,back = None,None
    if forward:
        stop = next((d for d,c,l in forward['counts'] if d>=30 and not l),m)
        print(offset,stop,forward['seconds'],forward['counts'][19:stop],flush=True)
        back = run(trim(packet,j,stop),stop,30,True)
        if back:
            assert back['counts'][-1][-1]==forward['counts'][stop-1][-1]
            print(offset,back['seconds'],back['counts'][-1],flush=True)
    (OUT/f'blocks{offset}.json').write_text(json.dumps(dict(seconds=time.perf_counter()-start,
         controls=checks,start=j,seed_returns=peak,stop=stop,forward=forward,reverse=back))+'\n')


if __name__=='__main__':
    main(int(sys.argv[1]))
