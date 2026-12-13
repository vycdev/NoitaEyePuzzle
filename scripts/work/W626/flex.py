from variable import *
from collections import defaultdict
flexlib=CDLL(str(TMP/'flex.dylib'))

def groups(words):
    cells=[]
    for w in words:
        if cells:cells.append([(),('#',)])
        p=tuple(fold(w,1,0))
        cells.append([p,p[:-1]] if len(w)%2 else [p])
    return cells

def run(words,y):
    cells=groups(words)
    data=[]
    labels={}
    for choices in cells:
        data.append(len(choices))
        for t in choices:
            data.extend([len(t),*(labels.setdefault(c,len(labels)) for c in t)])
    out=(c_longlong*2)()
    ok=flexlib.flex(len(cells),arr(data),len(y),arr(y),out)
    return [ok,*out]

def brute(words,y):
    for layout in product(*groups(words)):
        a=[i for i,w in enumerate(layout) for t in w]
        for j in range(len(a)-len(y)+1):
            pools={}
            for (i,x),n in Counter(zip(a[j:],y)).items():
                t={k for k,c in Counter(layout[i]).items() if c>=n}
                pools[x]=pools.get(x,t)&t
                if not pools[x]:break
            else:return True
    return False

def tests(call):
    count=0
    for words in product(['A','AB','AAA','ABC','ABBA','ABBAC','AAAAAA'],repeat=2):
        for y in product(range(3),repeat=5):
            assert call(words,y)[0]==brute(words,y)
            count+=1
    return count

def plants(call,lang,vv):
    for k in range(12):
        g=rng('flex'+lang,k)
        w=vv[k][:60]
        a=[]
        for choices in groups(w):
            z=g.choice(choices)
            a.extend(g.sample(z,len(z)))
        # Require a manageable short witness with free permutations.
        y=codes(a[1:28])
        assert call(w,y)[0]

def main():
    start=perf_counter()
    count=tests(run)
    y=eyes()[1][4][2:]
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        plants(run,lang,vv)
        for d in (0,1):
            block=[]
            for h,w in enumerate(vv,1):
                block.append(run(w[::-1] if d else w,y))
                if h%5==0:print(lang,d,h,sum(r[0] for r in block),sum(r[1] for r in block),max(r[2] for r in block),flush=True)
            rows[lang+str(d)]=block
    save('flex',dict(elapsed=perf_counter()-start,tiny=count,plants=24,rows=rows))
if __name__=='__main__':
    main()
