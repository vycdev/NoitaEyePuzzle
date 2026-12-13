from common import *
from time import perf_counter

lib=c.CDLL(str(TMP/'trim.dylib'))
lib.trim.restype=None

def runone(runs,z,mode):
    ends=list(accumulate(map(len,runs)))
    words=[w for run in runs for w in run]
    tags=ids([''.join(sorted(x)) if mode else x for x in words])
    sizes=ints(list(map(len,words)))
    assert max(sizes)<=20
    tables=[]
    for rev in range(2):
        out=(c.c_uint64*(136*136*2*3))()
        lib.trim(len(runs),ints(ends),sizes,ints(tags),len(z),z,out,rev)
        tables.append(out)
    assert bytes(tables[0])==bytes(tables[1])
    return [[list(divmod(k,136))+out[3*k:3*k+3] for k in range(t*136**2,(t+1)*136**2) if out[3*k]] for t in range(2)]

def brute(runs,z,mode):
    counts=[{},{}]
    for run in runs:
        for i in range(len(run)):
            for j in range(i+1,len(run)+1):
                tags=[''.join(sorted(x)) if mode else x for x in run[i:j]]
                size=sum(map(len,tags))
                types=sum(x>=2 for x in Counter(tags).values())
                mass=size-sum(map(len,set(tags)))
                for a in range(len(z)-size+1):
                    bags=[]
                    u=a
                    for t in tags:
                        bags.append(sorted(z[u:u+len(t)]))
                        u+=len(t)
                    pairs=[(x==y,bags[k]==bags[l]) for k,x in enumerate(tags) for l,y in enumerate(tags)]
                    if (True,False) in pairs:continue
                    for h in range(2):
                        if not h and (False,True) in pairs:continue
                        row=counts[h].setdefault((types+136*h,mass),[0,0,0])
                        row[0]+=1
                        row[1]+=size==len(z)
                        row[2]=max(row[2],size)
    return [[list(k)+v for k,v in sorted(d.items())] for d in counts]

def main():
    start=perf_counter()
    rand=rng('trim',0)
    for i in range(50):
        runs=[[rand.choice(['AA','AB','BA','CDE','CED','EFFD','DFEF','A','B']) for _ in range(10)] for _ in range(2)]
        z=bytes(rand.randrange(3) for _ in range(16))
        assert runone(runs,z,i%2)==brute(runs,z,i%2)
    _,eye,_=eyes()
    data=[]
    for lang in BOOKS:
        runs=verse(lang)
        for mode in range(2):
            for d in [1,-1]:
                table=[runone(runs,y[::d],mode) for y in eye]
                data.append(table)
                for h in range(2):
                    rows=[(k%136,m,n,f,l) for t in table for k,m,n,f,l in t[h]]
                    print(lang,mode,d,h,sum(r[2] for r in rows),max(r[0] for r in rows),max(r[1] for r in rows),sum(r[2] for r in rows if r[0]>=3 and r[1]>=12),flush=True)
    save('trim.json',dict(data=data,seconds=perf_counter()-start))
if __name__=='__main__':main()
