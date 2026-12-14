"""Cross-check compact receipts and scalar phase windows, no offsets retained."""
from common import *
import eyes
import permute
from math import comb
from random import Random


def read(key):
    return json.loads((OUT/(key+'.json')).read_text())


def scalar(ts,panels,base,direction,length):
    # Modular exponentiation by clock in the original PM recurrence.
    # Split by directly evaluating the first two rounded useful bins.
    rng=[base*pow(16807,t,P)%P for t in range(1-length,136+length)]
    start=length-1
    h=[0]*83
    hp=h[:]
    for j in range(length):
        v=rng[start+j*direction:start+j*direction+136]
        def forced(row):
            return (len(row)>=2 and len({(2*v[t]+P)//(2*P) for t in row})==2
                    and len({(4*v[t]+P)//(2*P) for t in row})>1)
        h[sum(map(forced,ts))]+=1
        hp[sum(any(forced(r) for r in group) for group in panels)]+=1
    return h,hp


def windows(traces,packets):
    rng=Random(732)
    stats=Counter()
    # Check every packed result on both sides of the discontinuities,
    # including a crossing of the final partial word and orbit seam.
    for i,k in enumerate(traces):
        ts=traces[k]
        panels=permute.view(packets[k])
        for z,sign in [('forward',1),('reverse',-1)]:
            distance=rng.choice([0,1,63,64,127,254,255,256])
            cut=(i%3+1)*P//4 + i%2
            anchor=cut*pow(G,-distance*sign,P)%P
            for root in (anchor,pow(G,-sign*255,P)):
                length=321
                h,u=scalar(ts,panels,root,sign,length)
                for table,hist,reorder in [(ts,h,False),(panels,u,True)]:
                    result=scan({k:table},z,first=root,limit=length,reorder=reorder)
                    assert hist==result['traces'][k]['histogram']
                    stats['scalar_phase_counts']+=length
    return stats


def orbit_check(key,table,hist):
    x,y=[read(key+m) for m in ['forward','reverse']]
    assert x['covered']==y['covered']==P-1
    assert x[table]==y[table]
    for z in [x,y]:
        assert z['total']==P*(P-1)//2 and z['cpu']<1500
        if key in ['','permute_']:
            assert z['squares_mod_2_64']==P*(P-1)*(2*P-1)//6%2**64
    for v in x[table].values():
        assert sum(v[hist])==P-1 and v['minimum']==next(i for i,c in enumerate(v[hist]) if c)
        assert not any(c%2 for c in v[hist])  # reflection s -> p-s
        if key in ['','permute_']:
            assert all(a==[P-1,0,0,0,0] for a in v['stages'].values())
        else:
            assert v['unresolved']==[0,0,0]
    return len(x[table])*(P-1)


def main():
    before=time.monotonic()
    info,traces,packets=eyes.inputs()
    named=read('named')
    assert all(digest(file)==val for file,val in named['files'].items())
    assert info==named['inputs'] and all(row['support']==82 for row in info.values())
    assert len(named['tests'])==18
    assert all(row[4]==0 for t in named['tests'].values() for row in t.values())
    results=dict(windows=windows(traces,packets))
    for k in ('','permute_','thirds_','continuing_'):
        table,hist=('traces','histogram') if k in ('','permute_') else ('table','hist')
        results[k+'trace_phase_checks']=orbit_check(k,table,hist)
    graph=read('graph')['results']
    assert all(v['peak']==max(v['bounds']) and v['peak']>2*30 for v in graph.values())
    for h in (3,9):
        x,y=[read('offset_'+str(h)+'_'+m)['rows'] for m in ['primary','verify']]
        for key in traces:
            assert x[key]['checked'][7]==(h+1)**7-h**7 and y[key]['checked'][7]==(h+1)**7
            want=(h+1)**9-h**9
            assert x[key]['certificates']==y[key]['certificates']
            for row in [x[key],y[key]]:
                assert row['unknown']==0 and row['excluded'][7]==row['total']==want
        results['spread_'+str(h)]=len(x)*want
    x,y=[read('pauses_'+m)['rows'] for m in ['primary','verify']]
    assert x==y and len(x)==48
    for k,v in x.items():
        assert v['total']==comb(N,int(k.split('-')[-1]))
    results['pauses']=dict(Counter({k:sum(v[k] for v in x.values()) for k in ['total','any_cap','only_reserved','unresolved']}))
    results['wall']=time.monotonic()-before
    print(results)
    save('audit.json',results)


if __name__=='__main__':
    main()
