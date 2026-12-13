from variable import *
alib=CDLL(str(TMP/'alias.dylib'))

def cells(w,s,sep):
    for i,word in enumerate(w):
        if sep and i:yield [(),('#',)]
        z=tuple(fold(word,s,0))
        yield [z,z[:-1]] if len(word)%2 else [z]

def trial_alias(w,y,s,sep):
    data=[]
    labels={}
    for choices in cells(w,s,sep):
        data.append(len(choices))
        for z in choices:
            data.extend([len(z),*(labels.setdefault(t,len(labels)) for t in z)])
    out=(c_longlong*2)()
    v=alib.alias(len(w)*(1+sep)-sep,arr(data),len(y),arr(y),out)
    return [v,*out]

def brute(w,y,s,sep):
    parts=list(cells(w,s,sep))
    for path in product(*parts):
        words=[z for z in path if z]
        for j,z in enumerate(words):
            for rem in range(1,len(z)+1):
                prev=z
                k=rem
                pool={}
                for u in words[j+1:]:
                    if k>=len(y):return True
                    if k+len(u)>len(y):return True
                    for t,n in Counter(u).items():
                        if n>1 or t not in prev:
                            ranks=set(y[k:k+len(u)])
                            pool[t]=pool.get(t,ranks)&ranks
                    if not all(pool.values()):break
                    k+=len(u)
                    prev=u
                else:
                    if k>=len(y):return True
    return False

def verify(call):
    tiny=0
    for s,sep in product(range(2),repeat=2):
        for words in product(['A','B','AA','AB','BA','AAA','ABC','ABBA','AAAA'],repeat=3):
            for y in product(range(2),repeat=5):
                assert call(words,y,s,sep)[0]==brute(words,y,s,sep)
                tiny+=1
    return tiny

def plants_alias(call,lang,vv):
    for k in range(12):
        g=rng('alias'+lang,k)
        w=['AAA','A','A','A','AAAA','AA']+vv[k][:60]
        s=k%2
        sep=k//2%2
        seq=[]
        for z in cells(w,s,sep):
            p=g.choice(z)
            seq+=g.sample(p,len(p))
        tokens=[(t,j%2) for t,h in groupby(seq) for j,_ in enumerate(h)]
        y=[v%13 for v in codes(tokens)][1:84]
        assert len(set(tokens[1:84]))>len(set(y))
        assert call(w,y,s,sep)[0]==1

def main(name,call):
    start=perf_counter()
    count=verify(call)
    y=eyes()[1][4]
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        plants_alias(call,lang,vv)
        for sep,s,d in product(range(2),repeat=3):
            key=f'{lang}-{s}{d}{sep}'
            result=[]
            for w in vv:
                if perf_counter()-start>1200:break
                r=call(w,y[::-1] if d else y,s,sep)
                result.append(r)
            rows[key]=result
            print(key,Counter(r[0] for r in result),sum(r[1] for r in result),round(perf_counter()-start,1),flush=True)
            save(name,dict(elapsed=perf_counter()-start,tiny=count,rows=rows))
if __name__=='__main__':
    main('alias',trial_alias)
