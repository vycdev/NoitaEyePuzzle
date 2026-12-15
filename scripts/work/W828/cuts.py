"""Find prefix contradictions which still work when panels are missing."""
from collections import Counter
import itertools as it
import time
import subprocess
import random

import model as m
import practice
import relax


class Pair:
    def __init__(self, packets, budget):
        self.p = []
        self.cpu = [0., 0.]
        self.size = len(packets)
        text = str(self.size)+"\n"+"".join(" ".join(map(str,[len(row),*row]))+"\n"
                                            for pk in packets for row in pk)
        for route in range(2):
            p = subprocess.Popen([m.BULK/"cuts", str(route), str(budget)],
                                 stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            p.stdin.write(text)
            p.stdin.flush()
            self.p.append(p)

    def test(self, mask, h, start=0, stop=None, first=0, last=82):
        cmd = f"{mask} {h} {start} {self.size if stop is None else stop} {first} {last}\n"
        for p in self.p:
            p.stdin.write(cmd)
            p.stdin.flush()
        answers = []
        for i,p in enumerate(self.p):
            *values,cpu = p.stdout.readline().split()
            self.cpu[i] = float(cpu)
            answers.append(list(map(int,values)))
        if any(q[0] == 3 for q in answers):
            raise m.Cap
        assert answers[0] == answers[1], answers
        return answers[0]

    def close(self):
        for p in self.p:
            p.stdin.close()
            assert p.wait() == 0


def controls():
    t0 = time.process_time()
    rng = random.Random(8285)
    plants, args = [], []
    for frame, texts, codes, digits, a, lang in practice.sample_packets():
        plants.append([m.encode(("  "+s)[:136], codes, digits, a) for s in texts])
        args.append((511,136,a%82,1))
    # Enumerate small binary rank rows, then test all ways of retaining them.
    blocks = [bytes(w) for w in it.product(range(2),repeat=3)]
    for x,y in it.product(blocks,repeat=2):
        plants.append([x,y]+[x]*7)
        args.append((rng.randrange(1,512),rng.randint(1,3),rng.randrange(82),1))
    for j in range(80):
        a = rng.randrange(82)
        mask = rng.randrange(1,512)
        h = rng.randint(8,38)
        pk = [bytes(rng.choices(range(82),k=40)) for _ in range(9)]
        sub = [row[:h] for i,row in enumerate(pk) if mask>>i&1]
        ok,b,d = relax.search_b(sub,82,relax.ends(sub,82,0,999),a,36,True,t0+30)
        assert ok is not None
        plants.append(pk)
        args.append((mask,h,a,int(ok)))
    c = Counter()
    # Limit the memory for the indexed version.
    for j in range(0,len(plants),40):
        pair = Pair(plants[j:j+40],35)
        for i,(mask,h,a,expected) in enumerate(args[j:j+40]):
            record = pair.test(mask,h,i,i+1,a,a+1)
            assert record[0] == expected, (record,j+i,expected)
            c[str(expected)] += 1
        pair.close()
        for i in range(2):
            c["native"+str(i)] += pair.cpu[i]
    c["python"] = time.process_time()-t0
    return c


def main():
    c = controls()
    print(c, flush=True)
    t0 = time.process_time()
    jobs = m.inputs()[1]
    packets = [pk for _,pk in jobs.values()]
    hmax = max(len(row) for pk in packets for row in pk)
    pair = Pair(packets,175)
    results, extrema = {}, {}
    ascending = {k:[i for i in range(1,512) if i.bit_count()==k] for k in range(1,10)}
    def test(mask,h):
        if (mask,h) not in results:
            answer = pair.test(mask,h)
            results[mask,h] = answer
        return results[mask,h][0]
    def dump():
        rows = [[mask,h,*r] for (mask,h),r in sorted(results.items())]
        m.save("cuts.json", dict(controls=c, cpu=pair.cpu, python=time.process_time()-t0,
                                  names=list(jobs), maximum=hmax, cells=rows, extrema=extrema))
    def boundary(mask, hi, lo=0):
        assert test(mask,hi)==0
        while hi>lo+1:
            mid=(hi+lo)//2
            val=test(mask,mid)
            if val==2:
                raise m.Cap
            if val==0:
                hi=mid
            else:
                lo=mid
        assert test(mask,hi)==0 and test(mask,hi-1)==1
        return hi
    try:
        # Get the nine-panel result first in case the smaller subproblems are hard.
        extrema["9"] = {"min":[boundary(511,hmax),511]}
        dump()
        for k, masks in ascending.items():
            hist=Counter(test(mask,hmax) for mask in masks)
            print(k,hist,pair.cpu,flush=True)
            dump()
        for k in reversed(range(1,10)):
            masks=ascending[k]
            if any(test(mask,hmax)==2 for mask in masks):
                continue
            bad=[mask for mask in masks if test(mask,hmax)==0]
            if not bad:
                continue
            best=(hmax+1,0)
            for mask in bad:
                v=test(mask,best[0]-1)
                if v==2:
                    raise m.Cap
                if v==0:
                    best=boundary(mask,best[0]-1),mask
            extrema[str(k)]={"min":best}
            dump()
            if k>=7 and len(bad)==len(masks):
                worst=(0,0)
                for mask in masks:
                    if worst[0]==hmax:
                        break
                    v=test(mask,worst[0]) if worst[0] else 1
                    if v==2:
                        raise m.Cap
                    if v==1:
                        worst=boundary(mask,hmax,worst[0]),mask
                extrema[str(k)]["max"]=worst
            print(k,extrema[str(k)],pair.cpu,flush=True)
            dump()
    except m.Cap:
        print("budget reached",pair.cpu,flush=True)
    finally:
        pair.close()
        dump()


if __name__=="__main__":
    main()
