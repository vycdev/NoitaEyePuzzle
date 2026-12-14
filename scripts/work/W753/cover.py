"""Follow-up 6. Sharp prefix and panel-subset bounds for unconstrained word charts."""
from functools import lru_cache
import random
import subprocess
import time
import frames as F

ALL=511
EAST=0b101010101
WEST=ALL^EAST


def partitions(size):
    # Restricted growth construction. Add the next panel to an existing
    # class or place it alone in a new final class.
    if not size:
        yield ()
        return
    bit=1<<(size-1)
    for prev in partitions(size-1):
        for j,group in enumerate(prev):
            yield prev[:j]+(group|bit,)+prev[j+1:]
        yield prev+(bit,)


def cover(size,allowed):
    @lru_cache(None)
    def count(mask):
        if not mask:
            return 0
        if allowed[mask]:
            return 1
        left=mask&-mask
        sub=mask^left
        best=size+1
        while True:
            if allowed[sub|left]:
                best=min(best,1+count(mask^sub^left))
            if not sub:
                return best
            sub=(sub-1)&(mask^left)
    value=count((1<<size)-1)
    check=min((len(groups) for groups in partitions(size)
               if all(allowed[g] for g in groups)),default=size+1)
    assert value==check
    return value


class Pair:
    def __init__(self):
        self.work=[subprocess.Popen([F.BULK/"gaps",str(i),"0","survey"],
                                    text=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
                   for i in range(2)]
        self.times=[0,0]
        self.calls=0
        self.nodes=[0,0]
        self.peak=[0,0]

    def decide(self,packet):
        self.calls+=1
        record="9 "+" ".join(str(x) for row in packet for x in (len(row),*row))+"\n"
        for child in self.work:
            child.stdin.write(record)
            child.stdin.flush()
        answers=[]
        for i,child in enumerate(self.work):
            result,num,t=child.stdout.readline().split()
            self.times[i]=float(t)
            self.nodes[i]+=int(num)
            self.peak[i]=max(self.peak[i],int(num))
            answers.append(int(result))
        if -1 in answers:
            return -1
        assert answers[0]==answers[1]
        return answers[0]

    def close(self):
        for child in self.work:
            child.stdin.close()
            assert child.wait()==0


def survey(pair,packet):
    lo,hi=0,max(map(len,packet))+1
    probes={}
    while hi>lo+1:
        h=(lo+hi)//2
        ok=pair.decide([row[:h] for row in packet])
        probes[h]=ok
        if ok<0:
            break
        if ok:
            lo=h
        else:
            hi=h
    assert probes[hi]==0 and probes[lo]==1
    # Ask about every subset, including all singletons. No need to infer
    # larger failures from smaller ones. Check hereditary consistency.
    table=[1]
    for mask in range(1,512):
        table.append(pair.decide([r if mask>>i&1 else b"" for i,r in enumerate(packet)]))
    assert table[-1]==0
    for mask in range(1,512):
        if table[mask]==1:
            for i in range(9):
                assert table[mask&~(1<<i)]!=0
    status=[]
    for unknown in (True,False):
        allow=[bool(t) if t>=0 else unknown for t in table]
        status.append(dict(streams=cover(9,allow),
                           smallest_no=min(m.bit_count() for m in range(1,512) if not allow[m]),
                           largest_yes=max(m.bit_count() for m in range(1,512) if allow[m]),
                           sides=allow[EAST] and allow[WEST],
                           triples=allow[7] and allow[448],
                           counts=[sum(allow[m] for m in range(1,512) if m.bit_count()==k)
                                   for k in range(1,10)]))
    return dict(first_failure=hi,probes=probes,optimistic=status[0],verified=status[1],
                cells="".join("?NY"[t+1] for t in table[1:]))


if __name__=="__main__":
    start=time.process_time()
    rng=random.Random(753)
    for n in range(1,7):
        for _ in range(20):
            cover(n,[rng.choice((True,False)) for i in range(1<<n)])
    pair=Pair()
    for t in range(1,10):
        for k in range(1,7):
            # Disjoint groups of k unique symbols. One group at most can
            # see a separator. Its first event can always be made empty.
            rows=[bytes(range(i*k,(i+1)*k)) if i<t else b"" for i in range(9)]
            assert pair.decide(rows)==int((t-1)*k<=36)
    wires=F.eyes()
    records={}
    for frame in F.frames(max(map(len,wires))-1):
        name=frame[0]
        item=survey(pair,F.unmask(frame,wires))
        print(name,item["first_failure"],item["verified"],item["cells"].count("?"),pair.times,flush=True)
        records[name]=item
        F.save("cover.json",dict(records=records,partition_checks=120,disjoint=54,
                                cpu=pair.times,python_cpu=time.process_time()-start,
                                calls=pair.calls,nodes=pair.nodes,peak=pair.peak))
        if max(pair.times)>1450:
            break
    pair.close()
