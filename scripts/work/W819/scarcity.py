"""Conservative lower-tail check using only repeats within the actual inserts."""
from short import *
from collections import defaultdict
R=ct.CDLL(str(TMP/'scarcity.dylib'))
R.maximum34.argtypes=[ct.c_char_p]*2

def maximum(rows):
    return R.maximum34(b''.join(rows),SIZES)

def direct(rows):
    result=0
    for p,q in PAIRS:
        for a in range(49,L[p]-24):
            for b in range(49,L[q]-24):
                if a==b:continue
                xx=rows[p][a:a+34]
                yy=rows[q][b:b+34]
                vals=list(zip(xx,yy))
                for k in range(25,len(vals)+1):
                    result=max(result,k-len(set(vals[:k])))
    return result

def known(rows,plants):
    counts=[]
    for p,a,q,b,n in plants:
        x=rows[p][a-1:a+n-1]
        y=rows[q][b-1:b+n-1]
        k=n-len(set(zip(x,y)))
        assert k==sum((x[j],y[j]) in zip(x[:j],y[:j]) for j in range(n))
        counts.append(k)
    return max(counts)

def trial12(lang,law,i):
    z,plants,state=short_sample(lang,law,i,'W819-scarcity')
    result=[]
    setting=MENU[i%4]
    for j in range(3):
        value=known(z[j],plants)
        result.append(value)
        for actual in ((BASE,state) if j<2 else (BASE,)):
            g=convert(z[j],D,actual,setting)
            vals=[maximum(convert(g,D,BASE,s,True)) for s in MENU]
            if actual==BASE:assert value<=vals[i%4]
            result.append(max(vals))
    return result

if __name__=='__main__':
    t=time.perf_counter()
    wire=[bytes(x[1:]) for x in I.E]
    eye=[]
    for s in MENU:
        rows=convert(wire,D,BASE,s,True)
        v=maximum(rows)
        assert v==direct(rows)
        eye.append(v)
    print(eye,flush=True)
    threshold=max(eye)
    meta=dict(eye=eye,fields='one_known one_full one_foreign two_known two_full two_foreign base_known base_full'.split())
    for lang,law in C.CELLS:
        vals=[]
        for i in range(4999):
            if i%50==0 and time.perf_counter()-t>1200:raise TimeoutError()
            vals.append(trial12(lang,law,i))
        h=list(map(Counter,zip(*vals)))
        tails=[1+sum(n for v,n in hist.items() if v<=threshold) for hist in h]
        meta[lang+'-'+law]=dict(hist=h,lower_numerators=tails)
        meta['seconds']=time.perf_counter()-t
        print(lang,law,tails,meta['seconds'],flush=True)
        save('scarcity.json',meta)
