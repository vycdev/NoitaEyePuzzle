"""Estimate only the work of visiting each possible contiguous subword."""
import sys
from screen import OUT, eyes, json, rng, time


def events(packet):
    for row in packet:
        last = {}
        for t,g in enumerate(row):
            if g in last:
                a = last[g]
                mask = sum(1<<j for j in last.values() if j>a)
                yield a,t,mask,82-bin(mask).count('1')
            last[g] = t


def fib(n):
    x,y = 0,1
    for _ in range(n):
        x,y = y,x+y
    return x


def draw(n,rand):
    # Uniform ordered compositions into runs of one and two, first F.
    v = 0
    side = 1
    while n:
        length = 1 if rand.randrange(fib(n+1))<fib(n) else 2
        v = (v<<length) | ((1<<length)-1)*side
        side ^= 1
        n -= length
    return v


def plan(packet,suffix):
    lower = 24 if suffix else 0
    last = 64 if suffix else 56
    reps = 256 if suffix else 384
    base = list(events(packet))
    # Rank bits are indexed from the later clock, so the first bit is F.
    widths = {}
    choices = {}
    for n in range(1,65):
        rand = rng('suffix' if suffix else 'order',n)
        samples = [draw(n,rand) for i in range(reps)] if 36<=n<=last else []
        for j in range(lower,137-n):
            trials = 0
            if samples:
                # The reverse of a uniform sample modulo reflection is also uniform modulo reflection.
                rows = [(1<<(a-j),m>>j,d) for a,t,m,d in base if j<=a and t<=j+n]
                if len(rows)<31:
                    trials = len(samples)
                else:
                    for sample in samples:
                        used = set()
                        for bit,mask,d in rows:
                            r = bin(mask&sample).count('1')+(0 if bit&sample else d)
                            used.add(r)
                            if len(used)>30:
                                break
                        trials += len(used)<=30
            cost = (fib(n+1)*(trials+int(not suffix))/(len(samples)+int(not suffix)) if samples else
                    fib(n+1) if n<36 else 0)
            if n==1:
                widths[j,n] = cost
                choices[j,n] = [j]
            else:
                value,k = min((widths[b,n-1],b) for b in (j,j+1))
                widths[j,n] = value+cost
                choices[j,n] = choices[k,n-1]+[j if k!=j else j+n-1]
    value,j = min((widths[a,64],a) for a in range(lower,73))
    seq = choices[j,64]
    print(value,j,seq)
    for i in list(range(j+64,136))+list(range(j-1,lower-1,-1)):
        if len(seq)==128:
            break
        seq.append(i)
    return dict(order=seq,estimated=value)


if __name__=='__main__':
    start = time.perf_counter()
    suffix = "--suffix" in sys.argv
    d = plan(eyes(),suffix)
    d['seconds'] = time.perf_counter()-start
    (OUT/('suffix_order.json' if suffix else 'order.json')).write_text(json.dumps(d)+'\n')
