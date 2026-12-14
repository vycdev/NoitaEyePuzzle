"""Compare complete W679 shuffle-law tag nulls. At most two native jobs."""
import math
import subprocess
import time

import forks


def parse(raw):
    lines = raw.decode().splitlines()
    ints = [list(map(int, row.split())) for row in lines[:-1]]
    assert len(ints) == 14
    return ints[0], ints[1:10], ints[10:], float(lines[-1])


def main():
    start = time.perf_counter()
    p = 2147483647
    assert math.gcd(16807,p) == 1
    records = forks.scan(forks.inputs())
    counts = forks.summary(records, forks.LABELS)
    assert 2*len(records) < 256
    packet = " ".join(str(sum(int(n) << (k*8) for k,n in enumerate(cell)))
                      for row in forks.weights(records) for cell in row).encode()
    binary = forks.ROOT / "generated/work_W694/deal"
    jobs = [subprocess.Popen([binary,str(mode)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
            for mode in [0,1]]
    for job in jobs:
        job.stdin.write(packet)
        job.stdin.close()
    results = []
    for job in jobs:
        data = job.stdout.read()
        assert job.wait() == 0
        results.append(parse(data))
    (sample, marg, hist, sec0), (empty, repeated, check, sec1) = results
    assert not empty and repeated == marg and hist == check
    assert all(sum(x)==p-1 for x in marg+hist)
    seeds = [*range(1,33), 234899046, p-1]
    expected = [v for seed in seeds for v in reversed(forks.w679.shuffle(seed)[0][74:])]
    assert expected == sample
    # Invert rounding intervals j-1/2 <= 82*s/p < j+1/2 using integer ceilings.
    lower = [max(1,min(p, ((2*j-1)*p+163)//164)) for j in range(84)]
    assert marg[-1] == [y-x for x,y in zip(lower, lower[1:])]
    rows = {}
    for c, h in zip(forks.COLS,hist):
        obs = counts[c[-1]][c[:-1]]["score"]
        while h[-1] == 0:
            h.pop()
        ge = sum(h[obs:])
        rows[c] = dict(hist=h, observed=obs, ge=ge, p=ge/(p-1),
                       mean=sum(k*v for k,v in enumerate(h))/(p-1))
    out = dict(n=p-1, sample_checks=len(seeds), marginals=marg, columns=rows,
               holm=forks.holm({k:r["p"] for k,r in rows.items()}),
               seconds=dict(physical=sec0, backward=sec1, wall=time.perf_counter()-start))
    forks.write("deal.json", out)
    print(rows, out["seconds"])


if __name__ == "__main__":
    main()
