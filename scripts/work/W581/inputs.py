"""Generate W581 input and controls. Run from repository root with -B."""
from pathlib import Path
import hashlib, json, random, re, sys, unicodedata, time
from functools import lru_cache

sys.path.append('scripts/work/W532')
import prepare as prior

D=Path('generated/work_W581')
O=Path('results/work/W581')
M=['P','1I','1W','2I','2W']

def rng(a,i):
    b=hashlib.sha256(f'W581|{a}|{i}'.encode()).digest()
    return random.Random(int.from_bytes(b,'big'))

def read():
    row=json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())[0]
    b=Path(row['path']).read_bytes()
    assert row['language']=='Finnish' and hashlib.sha256(b).hexdigest()==row['sha256']
    s=unicodedata.normalize('NFC',b.decode('utf-8-sig')).replace('\r','')
    blocks=re.split(r'^ +\w+ runo *$',s,flags=re.M)[1:]
    blocks[-1]=blocks[-1].split('*** END OF')[0]
    runs=[[tuple(re.findall(r'[^\W\d_]+',l.upper())) for l in block.splitlines() if any(c.isalpha() for c in l)] for block in blocks]
    alt=[]
    for l in s.splitlines():
        if l.strip().endswith(' runo') and len(l.split())==2:
            alt.append([])
        elif l.startswith('*** END OF'): break
        elif alt:
            words=''.join(c if c.isalpha() else ' ' for c in l.upper()).split()
            if words: alt[-1].append(tuple(words))
    assert runs==alt and len(runs)==50
    return runs

@lru_cache(None)
def line(words):
    # Store base letter plus four independent mark bits as separate streams.
    out=[bytearray() for _ in M]
    seen=[set(),set()]
    for w in words:
        plain=bytes(abc.index(c) for c in w)
        out[0].extend(plain)
        for k in (1,2):
            hit=len(w)>=k and w[:k] in seen[k-1]
            if len(w)>=k: seen[k-1].add(w[:k])
            marked=bytes(c+32 for c in plain) if hit else plain
            out[2*k-1].extend(marked[:1]+plain[1:])
            out[2*k].extend(marked)
    return tuple(map(bytes,out))

def flags(s):
    f=0
    z=bytearray()
    last=None
    for v in s:
        f=1-f if v==last else 0
        z.append(v+64*f)
        last=v
    return bytes(z)

def book(runs,i):
    g=rng('words',i)
    with (D/f'b{i}').open('wb') as f:
        for run in runs:
            lines=[]
            for l in run:
                w=list(l)
                if i: g.shuffle(w)
                lines.append(tuple(w))
            streams=[b''.join(a) for a in zip(*(line(l) for l in lines))]
            f.write(bytes([len(lines)%256,len(lines)//256]))
            for l in lines: f.write(bytes([len(l),*map(len,l)]))
            for s in streams: f.write(s)
            yield lines,streams

def plant(g,s,n,h,collision):
    while True:
        ranks=dict(zip(sorted(set(s)),g.sample(range(83),len(set(s)))))
        y=[ranks[c] for c in s]
        if prior.legal(y,h): break
    for j in g.sample(range(1,n),n-1):
        for i in range(j):
            if (s[i]!=s[j])!=collision: continue
            z=y.copy()
            z[j]=y[i] if collision else next(v for v in range(83) if v not in y)
            if prior.legal(z,h): return y,z
    raise AssertionError

def main():
    global abc
    t=time.perf_counter()
    runs=read()
    abc=''.join(sorted(set(c for r in runs for l in r for w in l for c in w)))
    assert len(abc)<=32
    chart,targets=prior.eyes()
    h=chart.index(66)
    assert list(map(len,targets))==prior.lens
    data=list(book(runs,0))
    info=dict(alphabet=abc,panels=prior.names,modes=M,head=h,
              lengths=prior.lens,distinct=list(map(lambda x:len(set(x)),targets)),
              runo_lengths=[len(s[0]) for _,s in data],
              lines=sum(map(len,runs)),words=sum(len(l) for r in runs for l in r),
              marks=[sum(x>=32 for _,s in data for x in s[m]) for m in range(5)])
    with (D/'queries').open('w') as f:
        for i in range(1000):
            g=rng('N1',i)
            for x in targets:
                while True:
                    y=x.copy()
                    if i: g.shuffle(y)
                    if prior.legal(y,h): break
                print(len(y),*y,file=f)
        controls=[]
        for m,mode in enumerate(M):
            seq=[flags(s[m]) for _,s in data]
            for i in range(24):
                g=rng('plants'+mode,i)
                n=prior.lens[i%9]
                r=g.randrange(50)
                a=seq[r]
                if i<9: p=0
                elif i<18: p=len(a)-n
                else:
                    # Internal starts including the second cell of a double.
                    starts=[j for j in range(1,len(a)-n) if (a[j]>=64 if i%2 else data[r][1][2][j]>=32)]
                    p=g.choice(starts)
                y,z=plant(g,a[p:p+n],n,h,i%2)
                print(r,p,n,*y,*z,file=f)
                controls.append([mode,r+1,p,n,'merge' if i%2 else 'split'])
    info['controls']=controls
    print({k:v for k,v in info.items() if k not in ('controls','runo_lengths')},flush=True)
    for i in range(1,40): list(book(runs,i))
    info['seconds']=time.perf_counter()-t
    (O/'inputs.json').write_text(json.dumps(info,indent=1)+'\n')
    print(info['seconds'])
if __name__=='__main__': main()
