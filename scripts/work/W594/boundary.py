from windows import stream
from draws import *
import subprocess

def main():
    books=samples.audit_books()
    result=[]
    for sec,original in zip(read(OUT/'signature.json'),read(OUT/'first.json')):
        lang=sec['language']
        book=books[lang]
        band=next(b for b in DEVELOPMENT if b.start==sec['band'])
        size=samples.PALETTES[lang]
        raw=subprocess.check_output([BULK/'boundary'],input=str(size)+'\n'+stream(book,band),text=True)
        *values,cpu=raw.split()
        assert list(map(int,values))==original['curve'][23:30]
        n,r,s,i,j,paths=original['peak']
        x=list(book[r][s:s+n+1])
        a,b=running.PAIRS[i],running.PAIRS[j]
        def extend(p,pair,m):
            fixed=[v for v in range(size) if (v*pair[0]+pair[1])%82==v]
            if (m-len(p))%2:
                if not fixed: return None
                p=[fixed[0]]+p
            return [0]*(m-len(p))+p
        equal=None
        for m in range(max(map(len,paths)),26):
            u,v=[extend(p,pair,m) for p,pair in zip(paths,[a,b])]
            if u is not None and v is not None:
                z=running.mix(u+x,a)[m:]
                y=audit.scan(v+x,*b,False)[m:]
                assert z[:-1]==y[:-1] and z[-1]!=y[-1]
                equal=m
                break
        result.append(dict(cpu=float(cpu),equal=equal,counts=list(map(int,values))))
    print(result)
    write(OUT/'boundary.json',result)

if __name__=='__main__':
    main()
