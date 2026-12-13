from windows import stream
from draws import *
import subprocess

def prove(x,i,j,mode):
    a=running.mix(x,running.PAIRS[i])
    b=audit.scan(x,*running.PAIRS[j],False)
    if mode==0: assert a==b
    table=dict(zip(b,a))
    assert len(set(table.values()))==len(table)==len(set(a))
    free=iter(sorted(set(range(82))-set(a)))
    t=[table[v] if v in table else next(free) for v in range(82)]
    assert sorted(t)==list(range(82))
    body=[66]
    for k,u in enumerate(x,1):
        p,q=running.PAIRS[j]
        body.append(audit.CHART[body[-1]][(t[u]+17*k)%82])
        v=(p*u+q)%82
        t[u],t[v]=t[v],t[u]
    assert [body]==emit([[0]+x],(*running.PAIRS[i],0))


def main():
    books=samples.audit_books()
    result=[]
    for lang in ['EN','FI']:
        book=books[lang]
        for band in DEVELOPMENT:
            lines=iter(subprocess.check_output([BULK/'signature'],input=stream(book,band),text=True).splitlines())
            data=[]
            for mode in [0,1]:
                part=[]
                for length in (8,16,25,34,64,97,135):
                    n,unique,pairs,tied,size,r,s,i,j=map(int,next(lines).split())
                    assert n==sum(len(book[k])-length+1 for k in band)
                    if size>1:
                        x=list(book[r][s:s+length])
                        prove(x,i,j,mode)
                        seq=[]
                        for p in running.PAIRS:
                            y=running.mix(x,p)
                            seq.append(tuple(y.index(v) for v in y) if mode else tuple(y))
                        assert seq.count(seq[i])==size
                    part.append(dict(length=length,n=n,singletons=unique,pairs=pairs,tied=tied,
                                     maximum=size,example=[r,s,i,j]))
                data.append(part)
            cpu=float(next(lines).split()[1])
            print(lang,band.start,[(r['pairs'],r['maximum']) for r in data[1]],cpu,flush=True)
            result.append(dict(language=lang,band=band.start,data=data,cpu=cpu))
    write(OUT/'signature.json',result)


if __name__=='__main__':
    main()
