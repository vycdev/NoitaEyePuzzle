"""Finite development language bound, relative to A's nearest rival per group."""
from draws import *
import struct,itertools,subprocess,resource,time
from model import PALETTES
import math

def build():
    dest=BULK/'logs'
    with dest.open('wb') as f:
        for q in itertools.product(range(29),repeat=4):
            f.write(struct.pack('=ii',*(round(1e6*running.term(q,size,tables[lang]))
                   for lang,size in PALETTES.items())))
    return dest

def score(b,lang):
    n,f,c=check[lang]
    terms=[]
    for i in range(len(b)-3):
        q=bytes(b[i:i+4])
        terms.append(math.log(1e-9 if max(q)>=n else (1+f[q])/(n+c[q[:3]])))
    return math.fsum(terms)

def one(lang,band):
    book=books[lang]
    name=lang+str(band.start)+'-80'
    path=BULK/name
    assert pin(path)==next(r['bulk'] for r in groups['records'] if r['name']==name)
    rows=[list(map(int,s.split())) for s in path.read_text().splitlines()]
    pairs=[]
    expected=[]
    def members(g):
        w,a=groups['groups'][g]
        return [(w,j) for j in range(a,9,w)]
    for g in range(58):
        _,h,d,*_=min((s for s in rows if s[0]==g),key=lambda s:s[2])
        for p,q in itertools.product(members(g),members(h)):
            pairs.append((*p,*q))
            expected.append(d)
    data=f'{int(lang=="FI")} {len(band)}\n'
    data+=''.join(str(k)+' '+''.join(chr(65+x) for x in book[k])+'\n' for k in band)
    data+=''.join(' '.join(map(str,p))+'\n' for p in pairs)
    res=subprocess.run([BULK/'bound',logs],input=data,text=True,capture_output=True,check=True)
    records=[]
    assert len(pairs)==len(res.stdout.splitlines())
    for item,d,line in zip(pairs,expected,res.stdout.splitlines()):
        dd,*nums=map(int,line.split())
        assert d==dd and len(nums)==54
        for model in ['EN','FI']:
            pts=[]
            for n in LENGTHS:
                value,k,i=nums[:3]
                del nums[:3]
                x=list(book[k][i:i+n])
                key=[*item[:2],x[0]]
                alt=[*item[2:],x[0]]
                wire=audit.forward([x],key)
                y=audit.invert(wire,alt)
                assert emit([x],key)==wire==emit(y,alt)
                gap=score(y[0][1:],model)-score(x,lang)
                assert abs(gap-value/1e6)<.00014
                pts.append([value,k,i])
            records.append(dict(keys=item,model=model,points=pts,total=sum(a[0] for a in pts)))
    print(name,len(records),max(r['total'] for r in records),flush=True)
    return dict(name=name,records=records,windows=sum(len(book[k])-n+1 for k in band for n in LENGTHS))
if __name__=='__main__':
    start=time.process_time()
    books,counts,check=sources()
    tables=running.tables_for(counts)
    groups=read(OUT/'groups.json')
    logs=build()
    records=[one(l,b) for l in books for b in DEVELOPMENT]
    write(OUT/'bound.json',dict(records=records,cpu=time.process_time()-start,
          native=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime))
