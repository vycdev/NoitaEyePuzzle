from fold import *
from trim import arr,CDLL
from ctypes import c_longlong
from itertools import chain
lib=CDLL(str(TMP/'variable.dylib'))

def trial(words,y,sep=False):
    a=arr(codes(''.join(words)))
    b=arr([len(w) for w in words])
    stats=(c_longlong*2)()
    ok=lib.variable(len(words),b,a,len(y),arr(y),int(sep),stats)
    return (ok,*stats)

def variants(w):
    p=fold(w,1,0)
    return {tuple(b[::step]) for b in (p,p[:len(w)//2]) for step in (1,-1)}

def brute_paths(words,sep):
    cells=[]
    for w in words:
        if sep and cells:cells.append([(),('#',)])
        cells.append(variants(w))
    return [sum(c,()) for c in product(*cells)]

def direct(z,y):
    return any(len(set(zip(z[i:i+len(y)],y)))==len(set(y)) for i in range(len(z)-len(y)+1))

def tiny(sep):
    count=0
    vocab=['A','B','AA','AB','AAA','ABC','ABBA','ABBAC']
    for words in product(vocab,repeat=3):
        paths=brute_paths(words,sep)
        for y in product(range(2),repeat=4):
            assert bool(trial(words,y,sep)[0])==any(direct(z,y) for z in paths)
            count+=1
    return count

def plant(vv,lang,sep,call):
    for k in range(12):
        g=rng('order'+lang,k)
        w=vv[k][:60]
        a=[]
        for word in w:
            if sep and a and g.randrange(2):a.append('#')
            a.extend(g.choice(sorted(variants(word))))
        y=codes(a[1:60])
        assert len(y)==59
        assert call(w,y,sep)[0]

def main(sep=False):
    start=perf_counter()
    count=tiny(sep)
    y=eyes()[1][4]
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        plant(vv,lang,sep,trial)
        for d in [0,1]:
            result=[]
            for h,words in enumerate(vv,1):
                w=words[::-1] if d else words
                ok,n,depth=trial(w,y[2:61],sep)
                row=[ok,n,depth]
                if ok:
                    row.extend(trial(w,y,sep))
                result.append(row)
                if h%10==0:print(lang,d,h,sum(r[1] for r in result),max(r[2] for r in result),flush=True)
            rows[lang+str(d)]=result
    save('variable'+str(int(sep)),dict(elapsed=perf_counter()-start,rows=rows,tiny=count,plants=24))
if __name__=='__main__':
    main('--sep' in sys.argv)
