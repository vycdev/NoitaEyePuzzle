"""One arbitrary break. Equal cards require equal letters, even across a break."""
from collections import Counter
import itertools
from functools import lru_cache
import time

from inputs806 import eyes, packets, slots, source, save, rng
from practice import exercise, check
from screen import indexed_pairs, signature, LIMIT


class Source:
    def __init__(self,data):
        self.data=data

    @lru_cache(None)
    def equal(self,d):
        bits = bytearray((len(self.data)+7)//8)
        for i in range(len(self.data)-d):
            if self.data[i]==self.data[i+d]:
                bits[i>>3] |= 1<<(i&7)
        return int.from_bytes(bits,'little')

    def allowed(self,w):
        first = {}
        keep = (1<<max(0,len(self.data)-len(w)+1))-1
        for i,v in enumerate(w):
            j = first.setdefault(v,i)
            if j<i:
                keep &= self.equal(i-j)>>j
        return keep

    def runs(self,wire,reversed_end):
        # Independent test. Scan until the first conflicting occurrence.
        data = self.data
        if reversed_end:
            data,wire = data[::-1],wire[::-1]
        previous = {}
        links = []
        for i,v in enumerate(wire):
            if v in previous:
                links.append((previous[v],i))
            previous[v]=i
        buckets = [[] for _ in range(len(wire)+1)]
        for p in range(len(data)):
            n = min(len(wire),len(data)-p)
            for a,b in links:
                if n<=b:
                    break
                if data[p+a] != data[p+b]:
                    n=b
                    break
            buckets[n].append(p)
        return buckets


def positions(bits):
    # Avoid quadratic extraction for dense masks.
    raw = bits.to_bytes((bits.bit_length()+7)//8,'little')
    for j,z in enumerate(raw):
        while z:
            p = z & -z
            yield 8*j+p.bit_length()-1
            z ^= p


def local(w,bank,route,back,buckets):
    total = 0
    selections = []
    for src,by in zip(bank,buckets):
        if route:
            total += sum(map(len,by[len(w):]))
            selections.append(by)
        else:
            m = src.allowed(w)
            total += bin(m).count('1')
            selections.append(m)
    def get():
        opts = Counter()
        for src,sel in zip(bank,selections):
            starts = itertools.chain.from_iterable(sel[len(w):]) if route else positions(sel)
            for offset in starts:
                if route and back:
                    offset = len(src.data)-len(w)-offset
                opts[src.data[offset:offset+len(w)]] += 1
        assert sum(opts.values())==total
        return opts
    return total,get


def test(wire,bank,route):
    if route:
        buckets = [[src.runs(wire,back) for src in bank] for back in (False,True)]
    else:
        buckets = [[None]*len(bank)]*2
    table = {}
    support = Counter()
    tried = 0
    for j in (range(1,len(wire)) if not route else range(len(wire)-1,0,-1)):
        halves = (wire[:j],wire[j:])
        (nl,getL),(nr,getR) = [local(w,bank,route,k,buckets[k]) for k,w in enumerate(halves)]
        passed,weighted = 0,0
        if nl and nr:
            left,right = getL(),getR()
            if route:
                # Swap sides. Every new posting intersection is with the
                # opposite source fragment to the primary route.
                pairs = ((a,b) for b,a in indexed_pairs(halves[::-1],(right,left),1))
            else:
                pairs = indexed_pairs(halves,(left,right),0)
            for a,b in pairs:
                tried += 1
                if tried>LIMIT:
                    raise TimeoutError('joins')
                text=a+b
                mapping = dict(zip(wire,text))
                assert all(mapping[v]==x for v,x in zip(wire,text))
                count = left[a]*right[b]
                support[text] += count
                passed += 1
                weighted += count
        table[j] = [nl,nr,passed,weighted]
    return table,support


def controls(data,cases):
    R = rng('pieces')
    checked = 0
    for _ in range(60):
        books = [bytes(R.choices(range(3),k=13)) for _ in range(2)]
        bank = list(map(Source,books))
        w = bytes(R.choices(range(4),k=8))
        direct = Counter()
        for j in range(1,len(w)):
            parts = [[s[i:i+n] for s in books for i in range(len(s)-n+1)] for n in (j,len(w)-j)]
            for a,b in itertools.product(*parts):
                text = a+b
                ok = len(set(zip(w,text)))==len(set(w))
                if ok:
                    direct[text]+=1
                checked+=1
        for r in (0,1):
            assert test(w,bank,r)[1]==direct
        Source.equal.cache_clear()
    planted = 0
    for events,g,s,mode,k in cases:
        if k>=6:
            continue
        for w,t in events:
            j=R.randrange(1,64)
            bank = [Source(t[:j]),Source(t[j:])]
            for r in (0,1):
                assert test(w,bank,r)[1][t]>0
            planted+=1
        Source.equal.cache_clear()
    return checked,planted


def main():
    before = time.monotonic()
    data,starts,sizes,_ = source()
    cases = exercise(data,starts,sizes)[1]
    tested = controls(data,cases)
    print('checks',tested,flush=True)
    bank = [Source(data),Source(data.replace(b'\x1d',b''))]
    rows,decks,_ = eyes()
    out = {}
    spent = [0.,0.]
    for f in (1,3):
        wires,g = slots(rows,list(range(83)),f)
        for _,rr,dd in packets(rows,decks):
            for B,s in dd.values():
                assert signature(*slots(rr,B,f))==signature(wires,g)
        opts = []
        for k,w in enumerate(wires):
            traces = []
            for r in (0,1):
                start = time.process_time()
                traces.append(test(w,bank,r))
                spent[r] += time.process_time()-start
                if spent[r]>1490:
                    raise TimeoutError('CPU')
            assert traces[0]==traces[1]
            table,hit = traces[0]
            kept = {t:count for t,count in hit.items() if check(sizes,[(w,t)],g,1,'free')=='ok'}
            opts.append(kept)
            out[f'{f}.{k}'] = dict(table=table,loose=[len(hit),sum(hit.values())],
                                  named=[len(kept),sum(kept.values())])
            print(f,k,sum(l*r>0 for l,r,_,_ in table.values()),len(hit),len(kept),spent,flush=True)
        if all(opts):
            for packet,rr,dd in packets(rows,decks):
                for d,(B,s) in dd.items():
                    sides,h = slots(rr,B,f)
                    selected = [{t:v for t,v in values.items() if check(sizes,[(side,t)],h,s,'pause')=='ok'}
                                for side,values in zip(sides,opts)]
                    tried = count = freq = 0
                    for a,b in indexed_pairs(sides,selected,0):
                        tried+=1
                        if tried>LIMIT:
                            raise TimeoutError('pair cap')
                        if check(sizes,list(zip(sides,(a,b))),h,s,'pause')=='ok':
                            count+=1
                            freq+=selected[0][a]*selected[1][b]
                    out[f'{f}.{packet}.{d}'] = [tried,count,freq]
    save('splice.json',dict(controls=tested,route_cpu=spent,results=out,wall=time.monotonic()-before))


if __name__ == '__main__':
    main()
