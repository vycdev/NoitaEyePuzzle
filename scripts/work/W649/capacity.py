"""Bounds on out-of-palette cells for period-ten switch systems."""
import subprocess
from collections import Counter
import screen as sc
from recount import anchors
from screen import ALPHABET, KEYS, LENGTHS, NAMES, OUT, R, books, eyes, it, json, time

PUNCT = """.,?!:;-'"()"""
PALETTES=[[i for i,x in enumerate(ALPHABET)
           if x in ALPHABET[:30] or (lower and x.isalpha()) or x in punct]
          for lower,punct in it.product([False,True],['',PUNCT])]
assert list(map(len,PALETTES))==[30,41,45,56]


def rng_for(label):
    return sc.random.Random(int.from_bytes(sc.hashlib.sha256(
        f'W649|{label}|1'.encode()).digest(),'big'))


def group(x):
    return (bin(x&85).count('1'),bin(x&42).count('1'))


def tiny(rng):
    for _ in range(160):
        n=rng.randrange(2,10)
        h=[rng.randrange(5) for i in range(n)]
        cap=Counter(group(x) for x in range(n) if rng.randrange(2))
        cost=min(sum(h)-sum(h[x] for x in s) for s in it.combinations(range(n),sum(cap.values()))
                 if Counter(group(x) for x in s)==cap)
        assert cost==sum(sum(sorted((h[y] for y in range(n) if group(y)==g),reverse=True)[cap[g]:])
                         for g in set(map(group,range(n))))


def run(jobs):
    parts=[' '.join(map(str,[len(p)]+p)) for p in PALETTES]
    for mode,cells,b in jobs:
        parts.append(f'{mode} {len(cells)} '+' '.join(f'{q} {y}' for q,y in cells)
                     +(' '+str(b) if mode>=0 else ''))
    answer=subprocess.run(['generated/work_W649/capacity'],input='\n'.join(parts)+'\n',
                          text=True,stdout=subprocess.PIPE,check=True)
    stream=iter(answer.stdout.splitlines())
    for mode,cells,b in jobs:
        rows=[list(map(int,next(stream).split())) for _ in range(83 if mode<0 else 1)]
        assert all(len(r)==(5 if mode==-1 else 13) for r in rows)
        yield rows
    assert next(stream,None) is None


def columns(packet,excluded,indices=range(9)):
    cols=[[] for i in range(10)]
    for i in indices:
        for t,y in enumerate(packet[i]):
            if t not in excluded[i]:
                cols[t%10].append((t//10,y))
    return cols


def test():
    rng=rng_for('class')
    tiny(rng)
    jobs=[]
    empty=[set() for _ in LENGTHS]
    for lang,poems in books():
        sample=[poem[:n-1] for n,poem in zip(LENGTHS,poems)]
        for k in KEYS:
            enc=sc.tables(k)[0]
            packet=sc.apply(sample,enc)
            for i,cells in enumerate(columns(packet,empty)):
                # switch fixes the all-zero word
                b=enc[i][0]
                jobs.append(((enc[i+10][0]-b)%83,cells,b))
    for rep in range(24):
        for cells in columns([[rng.randrange(30) for _ in range(n-1)] for n in LENGTHS],empty):
            images={}
            for g in sorted(set(map(group,R))):
                members=[x for x in R if group(x)==g]
                images.update(zip(members,rng.sample(members,len(members))))
            b,d=rng.randrange(83),rng.randrange(83)
            jobs.append((d,[(q,(images[x]+b+q*d)%83) for q,x in cells],b))
    for block in run(jobs):
        assert block[0][0]<=30 and not any(block[0][1:])
    # Independent exhaustive tiny active-bin checks against actual compiled code.
    toy=[]
    for i in range(100):
        selected=rng.sample([x for x in R if group(x)==(2,1)],8)
        toy.append((0,[(0,rng.choice(selected)) for _ in range(29)],0))
    for (_,cells,_),block in zip(toy,run(toy)):
        h=Counter(y for q,y in cells)
        for j,p in enumerate(PALETTES):
            slots=sum(group(y)==(2,1) for y in p)
            assert block[0][9+j]==min(len(cells)-sum(h[x] for x in s)
                                     for s in it.combinations(h,min(len(h),slots)))


def combine(phases):
    def reduce_row(row):
        return [max(row[0])]+[sum(v) for v in row[1:]]
    zero=reduce_row(list(zip(*(p[0] for p in phases))))
    common=list(map(min,zip(*(reduce_row(list(zip(*col))) for col in zip(*phases)))))
    free=reduce_row(list(zip(*(list(map(min,zip(*p))) for p in phases))))
    assert all(0<=a<=b<=c for a,b,c in zip(free,common,zero))
    return [zero,common,free]


def main():
    start=time.perf_counter()
    test()
    packet,_,_=eyes()
    sets={'all':[set() for _ in packet],'late':[set(range(23)) for _ in packet],
          'free':anchors(packet)}
    result={}
    for name,fixed in sets.items():
        cols=columns(packet,fixed)
        blocks=list(run([(-2,c,None) for c in cols]))
        out=combine(blocks)
        for row in out:
            assert all(row[j]<=row[j+4]<=row[j+8] for j in range(1,5))
        result[name]=dict(cells=sum(map(len,cols)),bounds=out,
                          phase_free=[list(map(min,zip(*p))) for p in blocks])
        print(name,result[name]['cells'],out,flush=True)
    triples=list(it.combinations(range(9),3))
    jobs=[(-1,c,None) for ids in triples for c in columns(packet,sets['all'],ids)]
    chunks=list(run(jobs))
    result['triples']={','.join(NAMES[i] for i in ids):combine(chunks[j:j+10])
                       for ids,j in zip(triples,range(0,len(chunks),10))}
    print('triples', [list(map(min,zip(*(v[i] for v in result['triples'].values())))) for i in range(3)])
    result['seconds']=time.perf_counter()-start
    print(result['seconds'])
    (OUT/'capacity.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__':
    main()
