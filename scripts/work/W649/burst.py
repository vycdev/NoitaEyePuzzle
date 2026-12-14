"""One- or two-neighbor substitution tolerance in anonymous windows."""
import subprocess
import sys
from capacity import rng_for
from screen import R,KEYS,WORD,OUT,books,eyes,it,json,tables,time,walk


def counts(a,b):
    def pattern(line):
        seen={}
        return tuple(seen.setdefault(x,j) for j,x in enumerate(line))
    def possible(x,y,k):
        return any(pattern(x[:t]+x[t+k:])==pattern(y[:t]+y[t+k:]) for t in range(49-k))
    return [sum(possible(a[i:i+48],b[j:j+48],k)
                for i in range(len(a)-47) for j in range(len(b)-47)) for k in [1,2]]


def cases(rng):
    for i in range(120):
        n=rng.randrange(1,84)
        a=[rng.randrange(n) for _ in range(48+i%3)]
        b=[rng.randrange(n) for _ in range(48+i%4)]
        if i%2:
            b[:48]=a[:48]
            for j in range(i%5):
                b[rng.randrange(48)]=rng.randrange(n)
        yield a,b,counts(a,b)
    for k in (1,2):
        for i in range(49-k):
            a=[rng.randrange(12) for _ in range(48)]
            rename=rng.sample(R,83)
            b=[rename[x] for x in a]
            b[i:i+k]=rename[12:12+k]
            c=counts(a,b)
            assert c[k-1]==1
            yield a,b,c
    for i in range(22):
        a=list(range(24))*2
        b=a[:]
        b[i]=25
        b[i+2]=26
        assert counts(a,b)==[0,0]
        yield a,b,[0,0]


def main(lang):
    start=time.perf_counter()
    tests=list(cases(rng_for('burst')))
    samples=dict(books())[lang]
    data=[len(tests)]
    for a,b,v in tests:
        data.extend([len(a),*a,len(b),*b,*v])
    packet,_,_=eyes()
    for row in packet+samples:
        data.extend([len(row),*row])
    for key in KEYS:
        enc=tables(key)[0]
        word=WORD[::1 if key[0]=='F' else -1]
        masks=[f'{ord(c)-64:05b}'[::1 if key[1]=='P' else -1] for c in word]
        adds=[int(mask,2) if key[1]=='V' else ord(c)-64 for c,mask in zip(word,masks)]
        data.extend(it.chain.from_iterable(enc[:10]))
        data.extend([(enc[10][0]-enc[0][0])%83,int(key[3]=='S'),*adds])
        data.extend(walk(x,mask,key[2]) for mask in masks for x in R)
    proc=subprocess.run(['generated/work_W649/burst'],input=' '.join(map(str,data)),text=True,
                        stdout=subprocess.PIPE,timeout=1200,check=True)
    records=[list(map(int,line.split())) for line in proc.stdout.splitlines()]
    assert len(records)==len(KEYS)
    assert all(n==10*595*sum(len(p)-47 for p in samples) and 0<=one<=two<=cand<=n
               for n,cand,one,two in records)
    elapsed=time.perf_counter()-start
    print(lang,len(tests),list(map(sum,zip(*records))),elapsed)
    (OUT/('burst_'+lang+'.json')).write_text(json.dumps(dict(bounds=dict(zip(KEYS,records)),
                                                    seconds=elapsed))+'\n')

if __name__=='__main__':
    main(sys.argv[1])
