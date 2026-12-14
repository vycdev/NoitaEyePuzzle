"""Generate decision-only capacity tests and compare abstract coverage on controls."""
import random
import subprocess
import time
from model import *
from independent import Reference, digits


def job(c,wire,limit,d,e=0,budget=CAP,other=False):
    a=[c.width,len(c.B)-1,limit,d,e,budget]
    if other:
        ref=Reference(c,len(c.B)!=83)
        tab=ref.tables()
        y=list(ref.y(wire))
    else:
        tab=tables(c)
        y=slots(c,wire)
    a.extend(it.chain.from_iterable(tab))
    a.extend((len(y),*y))
    return ' '.join(map(str,a))+'\n'


def native(jobs,other=False):
    prog='audit' if other else 'project'
    raw=subprocess.check_output([str(TMP/prog)],input=''.join(jobs),text=True)
    parsed=[list(map(int,s.split())) for s in raw.splitlines()]
    assert len(parsed)==len(jobs)
    return parsed


def random_case(rng,c):
    data=bytearray(c.frame(0));prev=c.previous()
    for _ in range(99-c.start):
        r=rng.randrange(82)
        prev=r+(r>=prev)
        data.append(prev)
    return bytes(data)


def pilot():
    # A bounded sample of leaves on random no-double panels only.
    rng=random.Random(SEED)
    for c in list(cells([3,4]))[:2]:
        wire=random_case(rng,c)
        for limit in [27,30,37]:
            for d,e in [(19,0),(19,1),(19,2),(18,1),(17,0),(16,0),(15,0)]:
                t=time.perf_counter()
                line=native([job(c,wire,limit,d,e,10000)])[0]
                print(c.name,limit,d,e,*line,round(time.perf_counter()-t,4),flush=True)


if __name__=='__main__':pilot()
