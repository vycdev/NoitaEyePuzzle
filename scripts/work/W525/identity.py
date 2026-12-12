"""Fresh placement vs sign identity contrasts. Earlier W,D,R held text reused."""
from transfer import *

def draw(b,panels,r):
    a,_,seq=matched.draw(b,panels,r)
    rand=[]
    for w,row in zip(seq[0],b.windows('R',a)):
        v=list(row)
        pool=[x for x in w if x.isdigit()]
        for j,c in zip(r.sample(range(len(v)),len(pool)),pool):v[j]=c
        rand.append(''.join(v))
    seq.append(rand)
    return seq

def inputs():
    start=time.perf_counter()
    res={}
    with (TMP/'identity.bin').open('wb') as f:
        for lang in s.BOOK:
            first,b=halves(lang)
            panels=matched.bins(b)
            for tag in [lang+'identity',lang+'identityCommon']:
                possible=[0]*3
                observed=[0]*3
                for i in range(256):
                    r=rng(tag,i)
                    seq=draw(b,panels,r) if tag.endswith('Common') else b.draw(r)[1]
                    key,packets=s.encode(b,r,seq)
                    marks=set(key['reserved'])
                    f.write(bytes(int(x in marks) for x in range(83)))
                    for j,p in enumerate(packets):
                        possible[j]+=any(len({row[t] for t in idx}&marks)>1 for row,idx in zip(p,s.FREE))
                        c=Counter((x,y) for _,v in segments(p) for x,y in zip(v,v[1:]) if (x in marks)!=(y in marks))
                        observed[j]+=sum(x>1 for x in c.values())
                        f.write(bytes(sum(p,[])))
                res[tag]=dict(possible=possible,obs=observed)
    res['seconds']=time.perf_counter()-start
    (OUT/'identityData.json').write_text(json.dumps(res)+'\n')

def evaluate():
    data=json.loads((OUT/'identityData.json').read_text())
    res=[]
    with (TMP/'identity.txt').open() as f:
        for lang in s.BOOK:
            for tag in [lang+'identity',lang+'identityCommon']:
                for mode in ('block','global','panel'):
                    v=[list(map(int,next(f).split())) for _ in range(2000)]
                    assert v[0]==data[tag]['obs']
                    for a,b in [(1,0),(0,2)]:
                        sample=[r[a]-r[b] for r in v]
                        rank=sum(y>=sample[0] for y in sample)
                        assert rank==sum(count for y,count in Counter(sample).items() if y>=sample[0])
                        res.append(dict(label=tag+'-'+mode+'-'+s.ARMS[a]+s.ARMS[b],rank=rank,
                               obs=sample[0],shift=sample[0]-sum(sample[1:])/1999,
                               means=[sum(x[1:])/1999 for x in zip(*v)]))
        assert not f.read()
    high=0
    assert len(res)==24
    for i,x in enumerate(sorted(res,key=lambda y:y['rank'])):
        high=max(high,(24-i)*x['rank'])
        x['holm']=min(1,high/2000)
    for x in res:print(x['label'],round(x['shift'],3),x['holm'])
    (OUT/'identity.json').write_text(json.dumps(res)+'\n')
if __name__=='__main__':
    if sys.argv[1]=='inputs':inputs()
    else:evaluate()
