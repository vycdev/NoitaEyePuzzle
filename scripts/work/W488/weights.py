"""Generate full-length positive controls and submit packet jobs."""
import time
import json
import subprocess
from screen import OUT, data, ABC, verses


def plant(book,sizes,key,r,b,d,f):
    out=[]
    m=len(key)
    for n in sizes:
        p=[(17*ABC.index(ch)+19)%83 for ch in book[:n]]
        c=[]
        for t,x in enumerate(p):
            if t<m:
                v=x+ABC.index(key[t])
            else:
                v=x+b*c[t-1]+d*c[t-m]-r*p[t-m]-f
            c.append(v%83)
        out.append(c)
        book=book[n:]
    return out


def main():
    start=time.perf_counter()
    packet=data()[2]
    sizes=list(map(len,packet))
    tasks=[]
    for key in ['SANGUINARIUM','SANGUISEXSANGUIS']:
        for r in [-1,1]:
            for book in verses():
                assert len(book)>=sum(sizes)
                for b,d,f in [(1,0,0),(0,0,0),(59,23,45),(82,82,82)]:
                    tasks.append((key,r,b,d,f,plant(book,sizes,key,r,b,d,f)))
            tasks.append((key,r,-1,-1,-1,packet))
    feed=[]
    for k,r,b,d,f,rows in tasks:
        feed.append(f'{k} {r} {b} {d} {f} {len(rows)}')
        feed.extend(' '.join(map(str,[len(row)]+row)) for row in rows)
    result=subprocess.check_output(['generated/work_W488/weights'],
                  input='\n'.join(feed)+'\n',text=True).splitlines()
    assert len(result)==len(tasks)
    stats=[]
    for (k,r,b,d,f,_),line in zip(tasks,result):
        n,w,e30,e45,pairs,s30,s45=map(int,line.split())
        if b>=0:
            assert n==s30==s45==1
        else:
            assert n==83**(2+(r==1))
            stats.append(dict(key=k,r=r,count=n,width=w,excess30=e30,excess45=e45,
                              pair_checks=pairs,survive30=s30,survive45=s45))
            print(stats[-1])
    (OUT/'weights.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
