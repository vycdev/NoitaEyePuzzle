"""Cross-check compact receipts and print aggregate numbers."""
from primary import *
from fractions import Fraction

def read(f):
    return json.loads((OUT/(f+'.json')).read_text())

def main():
    start=time.perf_counter()
    A=read('primary')
    X=read('conditional')
    C=read('cache')
    B=read('scan')
    E=read('offers')
    G=read('contract')
    D=read('audit')
    assert all(r['offered']>0 and r['actual']!=r['rank'] for r in E['events'])
    assert [r['sites'] for r in E['events'] if r['unequal']]==[[26,40,53],[36,57,80],[49,72,99]]
    print('depths',sum(A['eye']['observed'][0].values()),'M hits',sum(A['eye']['pooled'][1].values()))
    assert sum(B['joint'].values())==B['denominator']
    assert Fraction(sum(int(k)*v for k,v in B['joint'].items()),B['denominator'])==sum(
        Fraction(r['difference'].get('0',0),sum(r['difference'].values())) for r in X['exact'] if r['eligible'])
    for row in C.values():
        if isinstance(row,dict) and 'joint' in row:
            assert sum(t[-1] for t in row['joint'])==4096
    assert D['checked']==10551
    finite=read('finite')
    tags=read('tagged')
    for cap in (2,3,5,9,17,33):
        row=finite[str(cap)]
        assert sum(t[-1] for t in row['joint'])==4096
        assert sum(t[-1] for t in row['joint'] if t[0]>=2)==row['power']
        assert row['observed']==[t for t in finite['33']['observed'] if t[-2]<cap]
    assert sum(tags['scores'].values())==sum(tags['panels'].values())==4096
    for p,n in tags['panels'].items():
        assert sum(tags['depths'][p].values())==n
    print('tagged W2+W3',[(i,sum(n for p in ['3','5'] for d,n in tags['depths'][p].items() if int(d)<=i)) for i in [1,2,4,8,16,32,82]])
    print('tag attempts',sum(tags['attempts'].values()))

    for law in 'MS':
        counts=[Fraction(),Fraction()]
        for p in (0,3,4,5):
            arm='M' if p in (3,5) else law
            data=read('moment'+arm+names[p])
            for r in data['rows']:
                if law=='M': assert r['den']==E['den'][names[p]]
                if p in (3,5):
                    row=G[names[p]]
                    assert row['den']==r['den']
                    assert sum(row['unequal'].values())==r['distinct_wait']
                    assert sum(row['equal'].values())==r['same_wait']
                for i,key in enumerate(('distinct_wait','same_wait')):
                    counts[i]+=Fraction(r[key],r['den'])
                print(law,names[p],r['start'],r['means'],data['seconds'])
        print(law,list(map(float,counts)),float(counts[1]/sum(counts)))
        if law=='M': assert abs(tags['identity']-float(1-Fraction(738,5095)/counts[0]))<1e-14
    for key in ('unequal','equal'):
        dist=Counter()
        for p in ('W2','W3'):
            for depth,n in G[p][key].items():
                dist[int(depth)]+=Fraction(n,G[p]['den'])
        print(key,min(dist),max(dist),float(sum(dist.values())))
        print([(i,float(sum(n for k,n in dist.items() if k<=i)/sum(dist.values()))) for i in [1,2,4,8,16,32,82]])
    keys=('primary','conditional','scan','cache','offers','audit','contract','momentME1','momentMW2','momentME3','momentMW3','momentSE1','momentSE3','finite','tagged')
    sizes=[(OUT/(k+'.json')).stat().st_size for k in keys]
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2
    print('total bytes',sum(sizes),'max',max(sizes))
    print('checked in',time.perf_counter()-start)
if __name__=='__main__': main()
