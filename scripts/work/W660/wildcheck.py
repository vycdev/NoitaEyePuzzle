from replay import *
from collections import defaultdict
import subprocess

def forms(w,p,q):
    a=flag(w[:p])
    b=flag(w[len(w)-q:])
    if not b:return [a]
    v=flag(b[0]+w[-q:])[1:]
    return [a+b,a+v]

def run():
    t0=time.perf_counter()
    book=read(True)[3]
    X=csv_rows()
    stream=[' '.join(map(str,[len(row)]+row)) for row in X]
    src=read()
    target=Counter()
    for i,j in pairs(src)['word']:
        x,y=src[i][2],src[j][2]
        k=next(n for n,v in enumerate(x) if v!=y[n])
        target[i,len(''.join(x[:k])),len(''.join(x[k+1:]))]+=1
    tags=[]
    for i,w in book:
        t=''.join(w)
        word=set()
        pos=0
        for v in w:
            word.add((pos,len(t)-pos-len(v)))
            pos+=len(v)
        for size in range(12,len(t)+1):
            for q in range(size+1):
                p=size-q
                parts=forms(t,p,q)
                both=''.join(parts)
                r={c:k for k,c in enumerate(sorted(set(both)))}
                stream.append(' '.join(map(str,[p,q,len(parts),int((p,q) in word),*map(r.get,both)])))
                tags.append((i,p,q,size,int((p,q) in word),target[i,p,q]))
    raw=subprocess.check_output(['generated/work_W660/wildcheck'],input=('\n'.join(stream)+'\n').encode()).splitlines()
    assert len(raw)==len(tags)
    h=defaultdict(Counter);lens=defaultdict(Counter)
    coords=[]
    for (i,p,q,size,w,n),row in zip(tags,raw):
        *loc,all_,late,same=map(int,row.split())
        assert len(loc)==6*(all_ if w else late)
        for k in range(0,len(loc),6):coords.append([i,p,q,w,*loc[k:k+6]])
        for tag,k in [('all',1),('whole',w),('original',n)]:
            if k:
                h[tag]['menus']+=k
                if all_:
                    h[tag].update(dict(all=k*all_,late=k*late,sameFlag=k*same,survivors=k))
                    lens[tag][size]+=k*all_
    v=dict(counts=h,lengths=lens,coords=coords,seconds=time.perf_counter()-t0)
    print(h,lens,len(coords),flush=True)
    (D/'wildcheck.json').write_text(json.dumps(v)+'\n')
    if (D/'replace.json').exists():
        expected=json.loads((D/'replace.json').read_text())
        assert expected['counts']==h and expected['lengths']==json.loads(json.dumps(lens))
if __name__=='__main__':run()
