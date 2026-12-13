"""Partial-window capacity by two independent necessary-and-sufficient tests."""
from functools import lru_cache
import itertools
import json
import time
from deal import OUT, route, D, inputs, audit_books, emit, LENS
from replay603 import from_csv, addresses


@lru_cache(200000)
def fits(bits):
    # A fitting arc exists iff some circular gap is at least 83-29.
    if not bits:
        return True
    first = (bits & -bits).bit_length()
    if first+83-bits.bit_length()>=54:
        return True
    last = first
    bits &= bits-1
    while bits:
        new = (bits & -bits).bit_length()
        if new-last>=54:
            return True
        bits &= bits-1
        last = new
    return False


def tapes(wires,d,inv,before):
    result=[]
    for row in wires:
        read = route(len(row),d,not inv)
        result.append([((i if before else t)%5,1<<row[t]) for i,t in enumerate(read)])
    return result


def windows(row,length):
    for start in range(len(row)-length+1):
        masks=[0]*5
        for phase,b in row[start:start+length]:
            masks[phase]|=b
        if all(map(fits,masks)):
            yield masks


def singles(rows):
    peaks=[]
    for row in rows:
        best=0
        for start in range(len(row)):
            masks=[0]*5
            for k,(phase,b) in enumerate(row[start:],1):
                masks[phase]|=b
                if not fits(masks[phase]):
                    break
                best=max(best,k)
        peaks.append(best)
    return peaks


def count(rows,length,early=False):
    bank=[list(windows(r,length)) for r in rows]
    total=0
    for a,b,c in itertools.combinations(bank,3):
        if not (a and b and c):
            continue
        for x,y in itertools.product(a,b):
            xy=[i|j for i,j in zip(x,y)]
            if all(map(fits,xy)):
                for z in c:
                    if all(fits(i|j) for i,j in zip(xy,z)):
                        if early:
                            return 1
                        total+=1
    return total


def gap(groups):
    # Lift around one observed point. Width 30 is less than a semicircle.
    for values in groups:
        if values:
            offset = values[0]
            diffs = [(x-offset+41)%83-41 for x in values]
            if max(diffs)-min(diffs)>29:
                return False
    return True


def list_windows(wire,d,inv,before,length):
    target = addresses(len(wire),d,inv)
    cells = sorted((i,(i if before else t)%5,wire[t]) for t,i in enumerate(target))
    for j in range(len(wire)-length+1):
        groups = [[] for _ in range(5)]
        for _,k,v in cells[j:j+length]:
            groups[k].append(v)
        if gap(groups):
            yield groups


def replay(wires,d,inv,before,length):
    bank = [list(list_windows(r,d,inv,before,length)) for r in wires]
    # Reverse panel order, prune using the last two panels.
    total = 0
    for a,b,c in itertools.combinations(bank[::-1],3):
        if not (a and b and c):
            continue
        for x,y in itertools.product(a,b):
            pair = [i+j for i,j in zip(x,y)]
            if gap(pair):
                total+=sum(gap([i+j for i,j in zip(pair,z)]) for z in c)
    return total


def check():
    tiny=0
    for n in range(1,5):
        for row in itertools.combinations_with_replacement(range(0,83,4),n):
            expected=any(all((v+k)%83<30 for v in row) for k in range(83))
            assert expected==fits(sum(1<<v for v in set(row)))==gap([row])
            tiny+=1
    cases=0
    for book in audit_books().values():
        for d,inv,before in itertools.product((1,2,3),(False,True),(False,True)):
            packet=[]
            for j in range(3):
                start,n=j,27
                p=[42]*n
                p[start:start+25]=book[j+1][:25]
                clock = list(range(n)) if before else route(n,d,not inv)
                for i in set(range(n))-set(range(start,start+25)):
                    k=next(k for k in range(2,25) if clock[k]%5==clock[i]%5)
                    p[i]=(p[k]+41)%83
                offsets=emit([0]*n,(d,inv,1))
                packet.append([(p[i]+offsets[i if before else t])%83
                               for t,i in enumerate(route(n,d,inv))])
            rows=tapes(packet,d,inv,before)
            for length in (25,26):
                assert count(rows,length)==replay(packet,d,inv,before,length)==int(length==25)
            cases+=1
    return tiny,cases


def main():
    start=time.monotonic()
    report={'controls':check(),'rows':[]}
    wires=inputs()[2]
    check_wires=from_csv()
    for before,d,inv in itertools.product((False,True),(1,2,3),(False,True)):
        rows=tapes(wires,d,inv,before)
        peaks=singles(rows)
        for wire,n in zip(check_wires,peaks):
            assert any(list_windows(wire,d,inv,before,n))
            assert not any(list_windows(wire,d,inv,before,n+1))
        independent=sorted(peaks)[-3]
        length=independent
        while not count(rows,length,True):
            length-=1
        passes=count(rows,length)
        assert passes==replay(check_wires,d,inv,before,length)
        assert count(rows,length+1)==replay(check_wires,d,inv,before,length+1)==0
        result=[before,d,inv,peaks,independent,length,passes]
        print(result,flush=True)
        report['rows'].append(result)
    report['seconds']=time.monotonic()-start
    print(report['controls'],report['seconds'])
    (OUT/'windows.json').write_text(json.dumps(report,indent=1)+'\n')


if __name__=='__main__':
    main()
