"""Interior-block obstruction for E3 at width 33."""
from trial import OUT,inputs,audit_books,random,hashlib,encode
from local import inventory,pattern
import itertools,time,json
from collections import defaultdict,Counter

def shapes(chunks,k):
    return tuple(pattern(s)[k] for s in chunks)
def canonical(chunks,k):
    return tuple(sorted(min(pattern(s)[k],pattern(s[::-1])[k]) for s in chunks))
def index(wire,k):
    # First enumerate all positions of long columns. Separately enumerate
    # numbers of short columns in the four gaps surrounding three longs.
    if not k:
        schedules=([4+int(i in ids) for i in range(33)] for ids in itertools.combinations(range(33),3))
    else:
        schedules=([4]*a+[5]+[4]*b+[5]+[4]*c+[5]+[4]*(30-a-b-c)
                   for a in range(31) for b in range(31-a) for c in range(31-a-b))
    result=defaultdict(list)
    for sizes in schedules:
        offsets=list(itertools.accumulate([0]+sizes))
        chunks=[wire[a:b] for a,b in zip(offsets,offsets[1:])]
        result[canonical(chunks,k)].append(shapes(chunks,k))
    assert sum(map(len,result.values()))==5456
    return result

def feasible(cols,matches,k,rad,cyclic):
    block=cols[3+rad:33-rad]
    if not block:
        return bool(matches)
    # Exact canonical multiset already matches. Removing the same block
    # pattern on both sides leaves the remaining multisets equal.
    for sign in (1,-1):
        wanted=shapes([s[::sign] for s in block],k)
        m=len(wanted)
        for actual in matches:
            for start in range(34-m):
                part=actual[start:start+m]
                if not cyclic:
                    if part==wanted:
                        return True
                elif not k:
                    if any(part==v[j:]+v[:j] for v in (wanted,wanted[::-1]) for j in range(m)):
                        return True
                else:
                    if any(all(part[(pos+step*i)%m]==wanted[i] for i in range(m))
                           for pos in range(m) for step in (1,-1)):
                        return True
    return False

def run_book(book,indices,k):
    hits=[[0,0] for _ in range(15)]
    for verse in book:
        if not k:
            starts=(i for i in range(len(verse)-134) if not any(
                a==b for a,b in zip(verse[i:i+102],verse[i+33:i+135])))
        else:
            starts=[]
            lo=0
            for j in range(33,len(verse)):
                if verse[j]==verse[j-33]:
                    lo=j-32
                if j-134>=lo:
                    starts.append(j-134)
        for i in starts:
            p=verse[i:i+135]
            cols=[p[j::33] for j in range(33)]
            matches=indices.get(canonical(cols,k))
            if not matches:
                continue
            for r in range(1,16):
                for mode in (0,1):
                    hits[r-1][mode]+=feasible(cols,matches,k,r,mode)
    return hits

def main():
    start=time.monotonic()
    rng=random.Random(630)
    for a,s in itertools.product((0,1),(1,-1,0)):
        p=bytes(rng.randrange(30) for _ in range(135))
        y=encode(p,(33,a,s,0))
        cols=[p[j::33] for j in range(33)]
        for k in (0,1):
            matches=index(y,k)[canonical(cols,k)]
            assert all(feasible(cols,matches,k,r,False) for r in range(1,16))
    wire=inputs()[1][4]
    idx=[index(wire,k) for k in (0,1)]
    book=audit_books()['EN']
    shuffle=[]
    for i,row in book.items():
        g=random.Random(int.from_bytes(hashlib.sha256(f'W630|EN-letters|{i}'.encode()).digest(),'big'))
        z=list(row)
        g.shuffle(z)
        shuffle.append(bytes(z))
    ref=json.loads((OUT/'verse.json').read_text())['detail']
    result={}
    for name,rows in [('EN-letters',book.values()),('EN-letters-shuffle',shuffle)]:
        h=run_book(rows,idx[0],0)
        assert h==run_book(rows,idx[1],1)
        assert h[-1]==[ref[name]['33'][4][2]]*2
        result[name]=h
        print(name,h,flush=True)
    (OUT/'radius.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,hits=result)))
if __name__=='__main__':
    main()
