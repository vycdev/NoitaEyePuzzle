"""Mirrored A calibration and pooled two-sided exact randomization ranks."""
from transfer import *
from fractions import Fraction
import statistics
def inputs():
    with (TMP/'primary.bin').open('wb') as f:
        for lang in s.BOOK:
            b=s.Book(lang)
            for i in range(96):
                r=rng(lang,i)
                key,packets=s.encode(b,r,b.draw(r)[1])
                f.write(bytes(int(x in key['reserved']) for x in range(83)))
                for p in packets:f.write(bytes(sum(p,[])))

def readrow(line):
    v=list(map(int,line.split()))
    assert len(v)==400
    z=[]
    for j in range(4):
        col=v[4+j::4]
        sd=statistics.pstdev(col)
        z.append((v[j]-statistics.mean(col))/sd if sd else None)
    return dict(raw=v[:4],z=z)

def analyze():
    original=json.loads((OUT/'primary.json').read_text())
    res={}
    mirror={}
    with (TMP/'mirrored.txt').open() as f:
        for lang in s.BOOK:
            data=[[readrow(next(f)) for j in range(3)] for i in range(96)]
            m=fit([[x[j]['z'] for x in data[:64]] for j in range(3)])
            n=[sum(score(x[j]['z'],m)[1] for x in data[64:]) for j in range(3)]
            mirror[lang]=dict(counts=n,m=m,data=data)
            print(lang,n)
        assert not f.read()
    (OUT/'mirror.json').write_text(json.dumps(mirror,separators=(',',':'))+'\n')
    with (TMP/'pool.txt').open() as f:
        for label,obs in [('A',original),('mirror',mirror)]:
            for lang in s.BOOK:
                cols=list(zip(*[list(map(int,next(f).split())) for j in range(5000)]))
                assert len(cols)==12
                assert [v[0] for v in cols]==[sum(x[j]['raw'][k] for x in obs[lang]['data'])
                                               for j in range(3) for k in range(4)]
                for j in [1,2]:
                    for k in range(4):
                        u,v=cols[k],cols[j*4+k]
                        diff=[x-y for x,y in zip(u,v)]
                        t=sum(diff)
                        dev=abs(diff[0]*5000-t)
                        rank=sum(abs(d*5000-t)>=dev for d in diff)
                        center=Fraction(t,5000)
                        verify=sum(count for d,count in Counter(diff).items()
                                   if abs(d-center)>=abs(diff[0]-center))
                        assert rank==verify
                        res[label+lang+s.ARMS[j]+str(k)]=dict(rank=rank,
                            W=[u[0],sum(u[1:])/4999],rival=[v[0],sum(v[1:])/4999])
        assert not f.read()
    high=0
    for i,k in enumerate(sorted(res,key=lambda k:res[k]['rank'])):
        high=max(high,res[k]['rank']*(len(res)-i))
        res[k]['holm']=min(1,high/5000)
        if high<=250:print(k,res[k])
    (OUT/'placement.json').write_text(json.dumps(res)+'\n')

if __name__=='__main__':
    if sys.argv[1]=='inputs':inputs()
    else:analyze()
