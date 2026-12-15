"""Classes of slot directions, independently expanded at every slot."""
import subprocess
import time
from collections import Counter
from prepare import GEN, KEYWORDS, inputs, pack, reset, rng, save


def create():
    seen = set()
    for L in range(1,11):
        for x in range(1<<L):
            seen.add(bytes(x>>(j%L)&1 for j in range(82)))
    menus = []
    with (GEN/'classes').open('wb') as f:
        for L in (11,12,13,27):
            key = KEYWORDS[-1] if L==27 else ''.join(chr(j+65) for j in range(L))
            letters = ''.join(dict.fromkeys(key))
            group = bytes(letters.index(c) for c in key)
            f.write(bytes([L,len(letters)])+group)
            hist = Counter()
            aliases = 0
            for x in range(1<<len(letters)):
                letter_bit = dict(zip(letters,map(int,reversed(f'{x:0{len(letters)}b}'))))
                bits = bytes(letter_bit[c] for c in key)
                period = next(p for p in range(1,L+1) if L%p==0 and bits[:p]*(L//p)==bits)
                hist[period] += 1
                expanded = (bits*82)[:82]
                aliases += expanded in seen
                seen.add(expanded)
                f.write(expanded)
            menus.append(dict(length=L,width=len(letters),period=hist,earlier=aliases))
    return menus,len(seen)


def controls():
    g,decks = inputs()
    tables = (GEN/'tables').read_bytes()
    rand = rng('extended')
    with (GEN/'extra_plants').open('wb') as f:
        for j in range(48):
            L = [11,12,13,27][j%4]
            key = KEYWORDS[-1] if L==27 else ''.join(chr(i+65) for i in range(L))
            letters = ''.join(dict.fromkeys(key))
            x = rand.randrange(1<<len(letters))
            word = [x>>letters.index(c)&1 for c in key]
            deck,rev,frame = j//4%2,j//8%2,1+2*(j//16%2)
            w = rand.randrange(167)
            slots = rand.sample(range(1,83),37)
            panels = []
            for v in g:
                d = reset(decks[deck],v[:frame])
                out = bytearray(v[:frame])
                for _ in v[frame:]:
                    r = rand.choice(slots)
                    out.append(d[r])
                    start = (w*82+(82-r if rev else r-1))*82
                    q = tables[start:start+82]
                    after = d[1:r]+d[:1]+d[r+1:]
                    dest = bytearray(82)
                    for a,b in enumerate(q):
                        if word[(r-1)%L]:
                            dest[b] = after[a]
                        else:
                            dest[a] = after[b]
                    d = d[r:r+1]+dest
                panels.append(bytes(out))
            f.write(bytes([w,rev,deck,frame,j%4,x%256,x//256])+pack(panels,decks))


if __name__=='__main__':
    menus,n = create()
    controls()
    print(menus,n,flush=True)
    s = time.monotonic()
    proc = subprocess.Popen(['./extended'],cwd=GEN,stdout=subprocess.PIPE,text=True)
    results = []
    for line in proc.stdout:
        print(line.strip(),flush=True)
        if line.startswith('test'):
            tests = line.strip()
            continue
        pid,lc,rc,*data = line.split()
        cells = []
        for field in data:
            length,count,leaves,bars,e1,joint,latest,*hist = map(int,field.split(','))
            assert sum(hist)==count
            cells.append(dict(L=length,n=count,leaves=leaves,bars=bars,e1=e1,joint=joint,last=latest,
                              first={i:v for i,v in enumerate(hist) if v}))
        results.append(dict(packet=int(pid),cumulative=[float(lc),float(rc)],cells=cells))
    assert proc.wait()==0 and len(results)==17
    save('extended',dict(menus=menus,distinct_including_short=n,tests=tests,results=results,
                         elapsed=time.monotonic()-s))
