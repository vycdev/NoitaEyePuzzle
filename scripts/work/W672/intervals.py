"""H: bit-parallel exact position exclusion for continuous PM offsets.

One lane for each 37-slot cyclic interval, one bit per absolute draw index.
Each transition consumes a variable number of generator draws.
"""
from collections import Counter
from itertools import product,groupby
from time import perf_counter
import sys
from literal import S, M, A, PM, I, EN, FI, HEAD, inv, data, save, ranks
from replay import draws
from reserved import initial
from suppress import emit, invert

WIDTH = 37
WINDOW = 4096
MAX_MESSAGE = 140
SAMPLERS = ("round","floor","mod")
LAWS = ("plain","skip","ahead","behind","retry")


def stream(sampler,b,n,reverse):
    if reverse:
        rand = draws(S)
        result = []
        for j in range(1,n+1):
            v = (S*pow(A,j,M))%M
            result.append(dict(round=rand(b),floor=int(v/M*b),mod=v-b*(v//b))[sampler])
        return result
    g = PM()
    result = []
    for _ in range(n):
        k = g.draw(b-1)
        result.append(k if sampler=="round" else (g.state*b)//M
                      if sampler=="floor" else g.state%b)
    return result


def limit():
    # Bound arbitrary use starting directly after the deal over 1,036
    # glyphs, plus the 4096-phase probe and 140 further events.
    size = 8192
    checks = {}
    while True:
        maximum = 1
        for sampler in SAMPLERS:
            src = stream(sampler,83,size,False)
            assert src == stream(sampler,83,size,True)
            longest = max(sum(1 for _ in g) for _,g in groupby(src))
            checks[sampler] = longest
            maximum = max(maximum,longest+1)
        if max(82+1036*maximum,82+WINDOW+MAX_MESSAGE*maximum)+maximum+1 < size:
            return maximum,checks
        size *= 2


def repeat(field,b,stride):
    return field * (((1 << (stride*b))-1)//((1<<stride)-1))


class Masks:
    def __init__(self,src,b,sign,reverse,maxstep):
        self.b,self.sign,self.reverse = b,sign,reverse
        self.maxstep = maxstep
        n = len(src)
        self.n = n
        self.stride = ((n+maxstep+7)//8)*8
        self.universe = repeat((1<<n)-1,b,self.stride)
        columns = [0]*b
        for t,x in enumerate(src):
            columns[x] |= 1<<t
        if not reverse:
            bands = []
            for z in range(b):
                bits = 0
                for a in range(WIDTH):
                    bits |= columns[(sign*(z-a))%b]
                bands.append(bits)
            self.allow = [sum(bands[(z-o)%b] << (self.stride*o) for o in range(b))
                          for z in range(b)]
        else:
            # Build by encoding each permissible letter, instead of subtraction.
            self.allow = [0]*b
            for origin in range(b):
                line = [0]*b
                for u,col in enumerate(columns):
                    for a in range(origin,origin+WIDTH):
                        line[(a+sign*u)%b] |= col
                for c in range(b):
                    self.allow[c] |= line[c] << (origin*self.stride)
        self.deltas = {}
        if b == 83:
            events = [Counter() for _ in range(83)]
            if reverse:
                # The last attempted offset must differ. Each consecutive
                # equal draw just before it gives another possible start.
                for j in range(1,n):
                    k = j-1
                    if src[k] == src[j]:
                        continue
                    while k >= 0 and src[k] == src[j-1]:
                        change = (sign*src[j]-sign*src[k])%83
                        events[change][j-k+1] |= 1<<k
                        k -= 1
            else:
                for k,v in enumerate(src):
                    j = k+1
                    while j<n and src[j] == v:
                        j += 1
                    if j<n:
                        events[sign*(src[j]-v)%83][j-k+1] |= 1<<k
            for step,group in enumerate(events):
                assert not group or max(group) <= maxstep
                self.deltas[step] = [(length,repeat(bits,b,self.stride))
                                     for length,bits in group.items()]
        if reverse and b == 82:
            self.order = {}
            for prev in I:
                rest = [v for v in I if v != prev]
                self.order[prev,"skip"] = rest
                self.order[prev,"ahead"] = rest[prev:]+rest[:prev]
                self.order[prev,"behind"] = self.order[prev,"ahead"][::-1]

    def range(self,k,width):
        assert k>=0 and k+width <= self.n
        return repeat(((1<<width)-1)<<k,self.b,self.stride)

    def coordinates(self,prev,c,law):
        if self.b == 83:
            return c
        assert prev != c
        if self.reverse:
            return self.order[prev,law].index(c)
        if law == "skip":
            return c-(c>prev)
        if law == "ahead":
            return (c-prev)%83-1
        assert law=="behind"
        return (prev-c)%83-1

    def advance(self,active,prev,c,law):
        z = self.coordinates(prev,c,law)
        if self.reverse:
            result = (active>>1)&self.allow[z]
            if law == "retry":
                for length,where in self.deltas[(c-prev)%83]:
                    result |= (active>>length)&where&self.allow[prev]
        else:
            result = (active & self.allow[z])<<1
            if law=="retry":
                first_miss = active & self.allow[prev]
                if first_miss:
                    for length,where in self.deltas[(c-prev)%83]:
                        result |= (first_miss & where)<<length
        return result

    def walk(self,seq,active,law):
        # The reverse traversal is from a generous terminal range.
        edges = zip(seq,seq[1:]) if not self.reverse else zip(seq[-2::-1],seq[:0:-1])
        for depth,(prev,c) in enumerate(edges):
            active = self.advance(active,prev,c,law)
            if not active:
                return depth,0
        return len(seq)-1,active


def plant(src,law,sign,origin,k,text,b):
    seq = [31]
    for v in ranks(text,HEAD):
        x = (origin+v)%b
        if law=="plain":
            z = (x+sign*src[k]) % b
            k += 1
        else:
            k,z = emit(k,seq[-1],x,law,sign,src.__getitem__)
        seq.append(z)
    return seq,k


def controls(reverse):
    tests = 0
    for sampler,b,sign in product(SAMPLERS,(82,83),(1,-1)):
        src = stream(sampler,b,512,reverse)
        m = Masks(src,b,sign,reverse,10)
        for law in LAWS:
            if (law in ("plain","retry")) != (b==83):
                continue
            for origin,text in ((0,EN),(69,FI)):
                seq,end = plant(src,law,sign,origin,39,text,b)
                start_bit = 1 << (origin*m.stride+(end if reverse else 39))
                wanted_bit = 1 << (origin*m.stride+(39 if reverse else end))
                k,active = m.walk(seq,start_bit,law)
                assert k==len(text) and active&wanted_bit
                tests += 1
            # Explicit paths at each eligible cursor for several wraps.
            for j in (0,1,7,31):
                seq = [5,66,79,24,52,15]
                x = m.range(0,len(src)) if reverse else m.range(0,32)
                length,valid = m.walk(seq,x,law)
                for o in (0,1,29,60,78):
                    expected = 0
                    for start in range(j,32):
                        options = {start}
                        for prev,c in zip(seq,seq[1:]):
                            nxt = set()
                            for cursor in options:
                                for v in range(o,o+WIDTH):
                                    if law=="plain":
                                        stop,y = cursor+1,(v+sign*src[cursor])%b
                                    else:
                                        stop,y = emit(cursor,prev,v,law,sign,src.__getitem__)
                                    if y == c:
                                        nxt.add(stop)
                            options = nxt
                        if reverse and options:
                            expected |= 1<<start
                        if not reverse:
                            for dest in options:
                                expected |= 1<<dest
                    got = (valid>>(o*m.stride))&((1<<m.stride)-1)
                    if reverse:
                        assert (got & (((1<<32)-1)^((1<<j)-1))) == expected
                    elif j==0:
                        assert got == expected
    return tests


def main(reverse):
    before = perf_counter()
    maxstep,run_lengths = limit()
    tests = controls(reverse)
    print("controls",tests,"runs",run_lengths,"maxstep",maxstep,flush=True)
    wires = data()
    # The largest end bit is inclusive. Pad lanes to avoid cross-talk.
    tape_len = 82+WINDOW+MAX_MESSAGE*maxstep
    groups = []
    for n in range(9,83):
        d,_ = initial(n)
        for kind,chart in [("raw",I),("D",d),("P",inv(d))]:
            rows = [[chart[c] for c in line] for line in wires]
            groups.append((n,kind,rows))
    hist = {law:Counter() for law in LAWS}
    top = {}
    summary = Counter()
    survivor = Counter()
    for sampler,b,sign in product(SAMPLERS,(82,83),(1,-1)):
        src = stream(sampler,b,tape_len,reverse)
        m = Masks(src,b,sign,reverse,maxstep)
        for n,kind,rows in groups:
            initial_mask = m.range(n,WINDOW)
            for law in (("plain","retry") if b==83 else ("skip","ahead","behind")):
                for i,row in enumerate(rows):
                    for start in (16,17):
                        seq = row[start-1:]
                        assert len(seq)-1<=MAX_MESSAGE
                        depth,alive = m.walk(seq,m.universe if reverse else initial_mask,law)
                        hist[law][depth] += 1
                        if depth>top.get(law,[-1])[0]:
                            top[law] = [depth,n,kind,sampler,sign,i,start]
                        if alive and (not reverse or alive&initial_mask):
                            survivor[law] += 1
                        summary[law,start] += 1
        print("done",sampler,b,sign,round(perf_counter()-before,3),survivor,flush=True)
    covering = sum(v*WINDOW*(83 if k[0] in ("plain","retry") else 82)
                   for k,v in summary.items())
    info = dict(backwards=reverse,checks=tests,longest_draw_runs=run_lengths,
                max_draws_per_event=maxstep,continuous_in_window=maxstep*1036<WINDOW,
                lane_stride=m.stride,window=WINDOW,origins_times_cursors=covering,
                panel_checks=sum(summary.values()),by_law_start={str(k):v for k,v in summary.items()},
                deepest=top,histograms=hist,remaining=survivor,seconds=round(perf_counter()-before,5))
    save("suffix.json" if reverse else "intervals.json",info)
    print(info["seconds"],covering,top,survivor)


if __name__ == "__main__":
    assert sys.argv[1:] in (["forward"],["backward"])
    main(sys.argv[1]=="backward")
