"""Find a common minimum support obstruction in raw opening coordinates."""
import functools
import subprocess
import time
from shared import IDS, GEN, book, cell, packets, rng, save, traces, validate_deal
from constraints import bits, masks
from proof import allowed


@functools.lru_cache(None)
def lanes(width):
    # Base-256 lanes: one byte per subset. Group subsets by cardinality.
    W = 1<<width
    patterns = []
    for b in range(width):
        k = 1<<b
        patterns.append(int.from_bytes((b'\1'*k+b'\0'*k)*(W//(2*k)),'little'))
    counts = bytes([0])
    for i in range(width):
        counts += counts.translate(bytes((v+1)%256 for v in range(256)))
    classes = [int.from_bytes(counts.translate(bytes(int(v==k) for v in range(256))),'little')
               for k in range(width+1)]
    return patterns,classes


def obstruction(mark,width):
    ok = int.from_bytes(mark,'little')
    patterns,classes = lanes(width)
    for i in reversed(range(width)):
        ok |= (ok >> (8<<i)) & patterns[i]
    for k,target in enumerate(classes):
        empty = target & ~ok
        if empty:
            return k,((empty & -empty).bit_length()-1)//8,bin(empty).count('1')
    return width+1,-1,0


def solve(text,rules,trailing=64):
    width = len(rules[0][1])
    blob = bytes(j+65 for j in text)+f' {width} {len(rules)} {trailing}\n'.encode()
    for shift,ls in rules:
        blob += (' '.join(map(str,[shift]+[sum(1<<j for j in a) for a in ls]))+'\n').encode()
    r = subprocess.run([str(GEN/'cover')],input=blob,capture_output=True,check=True)
    marked,answer = r.stdout[:1<<width],r.stdout[1<<width:]
    # Replay every attained mask by bytewise translation down each column
    # instead of a sliding inner loop over positions in one excerpt.
    n = len(text)-trailing+1
    seen = bytearray(1<<width)
    for shift,ls in rules:
        cols = [0,0,0]
        for j,letters in enumerate(ls):
            lut = bytes((1<<(j%8)) if i in letters else 0 for i in range(256))
            cols[j//8] |= int.from_bytes(text[shift+j:shift+j+n].translate(lut),'little')
        lo,mi,hi = [v.to_bytes(n,'little') for v in cols]
        for x,y,z in zip(lo,mi,hi):
            seen[x+256*y+65536*z]=1
    assert seen==marked
    got = obstruction(seen,width)
    assert got==tuple(map(int,answer.split()))
    return got,float(r.stderr)


def tiny():
    r = rng('cover')
    for _ in range(40):
        text = bytes(r.choices(range(4),k=13))
        w = r.randint(3,8)
        rules = [(i,[set(r.sample(range(4),r.randint(1,4))) for _ in range(w)]) for i in [0,1]]
        got,_ = solve(text,rules,w+1)
        nope = [m for m in range(1<<w) if not any(all(text[i+s+j] in a[j] for j in bits(m))
                for i in range(len(text)-w) for s,a in rules)]
        size = min([bin(m).count('1') for m in nope]+[w+1])
        best = [m for m in nope if bin(m).count('1')==size]
        assert got==(size,min(best or [-1]),len(best))


if __name__=='__main__':
    validate_deal()
    tiny()
    start = time.process_time()
    text = book()
    results, cpu = {},0
    for tag,w,decks in packets():
        rules = {'east1':[],'east4':[]}
        for cid in IDS:
            c = cell(cid,decks)
            ys,ev = traces(c,w)
            if ys is None:
                continue
            M = masks(c)
            for name,p,end in [('east1',0,24),('east4',6,20)]:
                options = []
                for i in range(3,end+1):
                    t = i-c.frame
                    legal = {j for j,b in enumerate(M[ys[p][t]]) if b & ((1<<(30+(t==0)))-1)}
                    assert legal==allowed(c.label(),w[p],i,c.B)
                    options.append(legal)
                rules[name].append((3-c.frame,options))
        results[tag] = {}
        for name,ls in rules.items():
            (size,m,ties),elapsed = solve(text,ls)
            cpu += elapsed
            results[tag][name] = dict(cells=len(ls),size=size,ties=ties,
                                      raw_c=[j+3 for j in bits(m)] if m>=0 else None)
        assert max(time.process_time()-start,cpu)<1500
        print(tag,time.process_time()-start,cpu,flush=True)
    save('cover',dict(tiny=40,cpp_cpu=cpu,python_cpu=time.process_time()-start,**results))
