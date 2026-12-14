"""Primary test. Counts only. The free pass is independent of slot permutation."""
from common import core,build,eyes,census,perf_counter,save,FRAMES,comb,OUT,json


def savings(counts):
    return sum((int(k)-1)*v for k,v in counts.items())


def enumerate_all():
    rows=eyes()
    data={}
    for c in FRAMES:
        body=core.frame(rows,c)
        start=perf_counter()
        d={}
        for mode,stop,label in [(0,9,'prefix'),(1,82,'runs')]:
            b,s=core.decks()[stop]
            a=census(mode,83,core.to_slots(body,b),s,hi=57)
            print(c,label,a,flush=True)
            d[label]=a
        if not any(r['capped'] for r in d.values()):
            assert d['prefix']['free']==d['runs']['free']
            d['max_savings']=savings(d['prefix']['free'])
        d['seconds']=round(perf_counter()-start,6)
        data[str(c)]=d
        save('all',data)


def menus():
    rows=eyes()
    data={}
    for c in FRAMES:
        for stop,(b,s) in core.decks().items():
            f=core.to_slots(core.frame(rows,c),b)
            for mode,name in [(2,'interval'),(3,'small')]:
                a=census(mode,83,f,s,hi=4)
                assert a['tested']==(3486 if mode==2 else sum(comb(83,k) for k in range(1,5)))
                print(c,stop,name,a,flush=True)
                data[f'c{c}_{stop}_{name}']=a
                save('menus',data)


def complete():
    # When all sizes above four have failed, the direct small census
    # already includes every survivor for all three continuation starts.
    allsets=json.loads((OUT/'all.json').read_text())
    menu=json.loads((OUT/'menus.json').read_text())
    totals={}
    for c,record in allsets.items():
        free=record['prefix']['free']
        assert free==record['runs']['free'] and 'max_savings' in record
        assert all(int(k)<=4 for k in free)
        for stop in core.STOPS:
            a=menu[f'c{c}_{stop}_small']
            assert a['free']==free
            for label in ('small','interval','all'):
                r=menu[f'c{c}_{stop}_{label}'] if label!='all' else a
                for off in ('free','reset','offset'):
                    if off!='free':
                        assert not r[off]['caps']
                    counts=r['free'] if off=='free' else r[off]['passes']
                    floor=83-savings(counts)
                    assert floor>max(core.TARGETS)
                    totals[f'{c}_{stop}_{label}_{off}']=floor
    save('bounds',totals)


if __name__=='__main__':
    build('check')
    enumerate_all()
    menus()
    complete()
