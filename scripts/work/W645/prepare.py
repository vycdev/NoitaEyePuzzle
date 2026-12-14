from screen import *
from random import Random

TMP=Path("generated/work_W645")


def runs(words):
    return [s for w,_ in words for s in re.findall('['+V+']+',w)]


def tiny(groups,y):
    # Enumerate every complete division and slice inside it.
    n=sum(len(g)-1 for g in groups)
    h=0
    for mask in range(1<<n):
        u=[]
        b=0
        for g in groups:
            u.append(g[0])
            for c in g[1:]:
                if mask&(1<<b):
                    u.append(c)
                else:
                    u[-1]+=c
                b+=1
        for i in range(len(u)):
            for j in range(min(len(y),len(u)-i)):
                if any(y[k]==y[j] and u[i+k]!=u[i+j] for k in range(j)):
                    break
                h=max(h,j+1)
    return h


def write(f,groups,panels):
    print(len(groups),len(panels),file=f)
    for r in groups:
        print(' '.join(''.join(str(V.index(c)+1) for c in g) for g in r),file=f)
    for y in panels:
        print(*y,file=f)


def cases():
    for i in range(96):
        rnd=Random(int.from_bytes(hashlib.sha256(f'W645|tiny|{i}'.encode()).digest(),'big'))
        g=[''.join(rnd.choices('AEI',k=rnd.randint(1,3))) for _ in range(5)]
        y=[rnd.randrange(5) for _ in range(9)]
        yield g,y
    for i in range(24):
        g=runs(book_cache[i])[:120]
        yield g,[g.index(s) for s in g[:36]]
        yield ['A','E','I'],[0,1,0]


if __name__=='__main__':
    book_cache=book()
    groups=[runs(w) for w in book_cache]
    assert all(set(w)&set(V) for r in book_cache for w,_ in r)
    with (TMP/'tapes').open('w') as f:
        for i,(g,y) in enumerate(cases()):
            if i<96:
                h=[tiny(g,y),tiny([s[::-1] for s in g[::-1]],y[::-1])]
            else:
                h= [36,36] if i%2==0 else [2,2]
            print(*h,file=f)
            write(f,[g],[y])
        print(-1,-1,file=f)
        write(f,groups,read_eyes())
    print(Counter(len(s) for r in groups for s in r))
