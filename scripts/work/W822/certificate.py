"""Find a minimum-cost set of panel prefixes for the original reader layouts."""
import itertools
import time
from collections import Counter
from prepare import A_SET, GEN, KEYWORDS, NAMES, core, reset, rng, save, sha


def read_packet(pid):
    data = iter((GEN/f'packet{pid}').read_bytes())
    decks = [bytes(next(data) for _ in range(83)) for _ in range(2)]
    panels = [bytes(next(data) for _ in range(next(data))) for _ in range(9)]
    assert next(data,None) is None
    return decks,panels


def maps(table):
    # Tail gathers explicitly, then old slot -> new slot independently.
    gather = [None]
    scatter = [None]
    for r,row in enumerate(table,1):
        inv = bytes(row.index(x) for x in range(82))
        gather.append((row,inv))
        dest = [bytearray(256),bytearray(256)]
        for old in range(83):
            if old!=r:
                slot = old if old else r
                dest[0][old] = 1+row.index(slot-1)
                dest[1][old] = 1+row[slot-1]
        scatter.append(tuple(map(bytes,dest)))
    return gather,scatter


def lists(d,wire,at,readers,gather):
    r = d.index(wire[at])
    if r not in readers:
        return at
    if at+1==len(wire):
        return 255
    tail = d[1:r]+d[:1]+d[r+1:]+bytes(174)
    best = 0
    for row in gather[r]:
        after = d[r:r+1]+row.translate(tail)
        best = max(best,lists(after,wire,at+1,readers,gather))
        if best==255:
            break
    return best


def positions(start,wire,frame,layout,scatter):
    todo = [(start,frame)]
    best = frame
    while todo:
        d,i = todo.pop()
        r = d[wire[i]]
        if not layout[r]:
            best = max(best,i)
        elif i+1==len(wire):
            return 255
        else:
            for perm in scatter[r]:
                todo.append((d.translate(perm),i+1))
    return best


def optimum(fail):
    # Choose the largest currently uncovered prefix requirement and branch
    # only on ways to rule that setting out. Every solution includes one.
    n = len(fail[0])
    single = min(max(col) for col in zip(*fail))
    if any(min(row)==255 for row in fail):
        return None,None
    unique = sorted(set(fail),key=lambda row:(min(row),sum(row)),reverse=True)
    full = (1<<len(unique))-1
    covers = []
    for col in zip(*unique):
        table = {}
        for i,k in enumerate(col):
            table[k] = table.get(k,0) | 1<<i
        union = 0
        for k in sorted(table):
            union |= table[k]
            table[k] = union
        covers.append(table)
    best = [sum(min(k,254) for k in map(max,zip(*unique)))+1,None]
    def branch(plan,cost,remain):
        if not remain:
            best[:] = [cost,plan]
            return
        i = (remain&-remain).bit_length()-1
        for extra,p,k in sorted((k-plan[p],p,k) for p,k in enumerate(unique[i]) if k<255):
            if extra+cost>=best[0]:
                break
            assert extra>0
            branch(plan[:p]+(k,)+plan[p+1:],cost+extra,remain&~covers[p][k])
    branch((0,)*n,0,full)
    assert best[1] and sum(best[1])==best[0]
    assert all(any(k<=budget for k,budget in zip(row,best[1])) for row in fail)
    return best[1],single


def second(fail,limit):
    # Assign prefix lengths in panel order. Only thresholds that remove a
    # remaining setting can improve on spending zero on the current panel.
    n = len(fail[0])
    table = list(set(fail))
    last = [[min(row[j:]) for row in table] for j in range(n)]
    def possible(ids,p,money):
        if not ids:
            return True
        if p==n or money<=0 or any(last[p][i]>money for i in ids):
            return False
        for length in sorted({table[i][p] for i in ids if table[i][p]<255 and table[i][p]<=money}|{0}):
            if possible([i for i in ids if table[i][p]>length],p+1,money-length):
                return True
        return False
    return possible(range(len(table)),0,limit)


def controls(banks):
    rand = rng('prefix')
    count = 0
    for width in range(1,5):
        for j in range(256):
            f = [tuple(rand.choice((1,2,3,255)) for _ in range(width)) for _ in range(1+j%9)]
            cost = min((sum(x) for x in itertools.product(range(4),repeat=width)
                        if all(any(a>=b for a,b in zip(x,y)) for y in f)),default=None)
            x,_ = optimum(f)
            assert (None if x is None else sum(x))==cost
            if cost:
                assert second(f,cost) and not second(f,cost-1)
            count += 1
    done = 0
    with (GEN/'plants').open('rb') as f:
        for i in range(48):
            w,rev,b,frame,lit,n = f.read(6)
            f.read(n)
            d = [f.read(83) for _ in range(2)][b]
            wires = [f.read(f.read(1)[0]) for _ in range(9)]
            f.read(sum(len(v)-frame for v in wires))
            if lit==255:
                continue
            g,s = maps(banks[w][::1-2*rev])
            allowed = {1+r for r in core.CODES[lit%4]}
            for v in wires:
                start = reset(d,v[:frame])
                loc = bytes(start.index(r) for r in range(83))
                assert lists(start,v,frame,allowed,g)==255
                assert positions(loc,v,frame,[k in allowed for k in range(83)],s)==255
                done += 1
    assert done==216
    return count,done


def main():
    raw = (GEN/'tables').read_bytes()
    banks = [[raw[i:i+82] for i in range(start,start+82*82,82)] for start in range(0,len(raw),82*82)]
    assert len(banks)==167
    tests = controls(banks)
    rows = []
    cpu = 0
    for pid in [*range(1,17),0]:
        before = time.process_time()
        decks,panels = read_packet(pid)
        failure = []
        layouts = [{x+1 for x in c} for c in core.CODES]
        starts = []
        for d in decks:
            for frame in [1,3]:
                start = reset(d,panels[0][:frame])
                loc = bytes(d.index(i) for i in range(83))
                if frame==3:
                    pos = bytearray(loc)
                    card = panels[0][2]
                    pos[d[0]],pos[card] = pos[card],0
                    loc = bytes(pos)
                starts.append((start,loc,frame))
        for table in banks:
            for inc in (1,-1):
                g,s = maps(table[::inc])
                for start,loc,frame in starts:
                    for layout in layouts:
                        rev = [i in layout for i in range(83)]
                        a = tuple(lists(start,v,frame,layout,g) for v in panels)
                        b = tuple(positions(loc,v,frame,rev,s) for v in panels)
                        assert a==b
                        failure.append(a)
        assert len(failure)==1336*4
        plan,single = optimum(failure)
        if plan:
            assert second(failure,sum(plan)) and not second(failure,sum(plan)-1)
        histogram = Counter(min(row) for row in failure)
        remaining = list(failure)
        sizes = []
        if plan:
            for j,width in enumerate(plan):
                if width:
                    remaining = [row for row in remaining if row[j]>width]
                    sizes.append([NAMES[j],width,len(remaining)])
            assert not remaining
        elapsed = time.process_time()-before
        if pid:
            cpu += elapsed
        assert cpu<600 and elapsed<1500
        rows.append(dict(packet=pid,settings=len(failure),hist_earliest=histogram,single=single,plan=plan,
                         steps=sizes,cpu=elapsed,sha256=sha(bytes(itertools.chain.from_iterable(failure)))))
        print(pid,plan,single,elapsed,flush=True)
    save('certificate',dict(controls=tests,records=rows,comparison_cpu=cpu))


if __name__=='__main__':
    main()
