"""Cross-check compact W713 receipts. Recompute the exceptional prefix parity
directly from original event equations, without constructing a tag vector.
Run other scripts first to regenerate numerical results.
"""
from collections import Counter
import json
from math import gcd
import frames
import field
import run


def receipt(name):
    return json.loads((frames.OUT/(name+'.json')).read_text())


def parity():
    msgs = frames.inputs()
    y,err = frames.packet(frames.decks()['D'],'F3',0,msgs)
    assert not err
    source = {}
    basis = {}
    for p,z in enumerate(y):
        for t in range(24):
            row = (1<<z[t])^(1<<164)
            for i in range(max(0,t-2),t):
                row ^= 1<<(82+z[i])
            source[p,t] = row
            selected = {(p,t)}
            while row:
                k = row.bit_length()-1
                if k not in basis:
                    basis[k] = (row,selected)
                    break
                a,b = basis[k]
                row ^= a
                selected ^= b
    ties = receipt('eye')['cells']['D_F3_U0']['2_1_1_fixed']['loss']['ties'][0]
    terms = receipt('lags_eye')['tie']
    assert len(ties)==41 and len(set(ties)&set(terms))==1
    for target in [terms]+[[ties[0],r] for r in ties[1:]]:
        goal = sum(1<<i for i in target)
        x = goal
        ids = set()
        while x:
            r,s = basis[x.bit_length()-1]
            x ^= r
            ids ^= s
        assert all(t<24 for p,t in ids)
        for key in ids:
            goal ^= source[key]
        assert goal==0
        if target==terms:
            print('Parity from',len(ids),'events:',sorted(ids))


def certificates(trials):
    for record in trials:
        g = 0
        for cert in record['proofs']:
            assert len(cert['rows'])==record['n']+len(cert['det'])-1
            assert len(set(map(tuple,cert['rows'])))==len(cert['rows'])
            g = gcd(g,*cert['det'])
        assert g==record['gcd']==1


def main():
    eye = receipt('eye')
    assert eye['inputs']==frames.file_hashes([frames.MSG,frames.TRI,frames.LIB,frames.DEAL])
    assert len(eye['cells'])==8
    for machine,v in eye['cells'].items():
        assert len(v)==22
        for key,x in v.items():
            n=x['first']
            assert x['full']['dim']==1 and x['full']['pairs']==3321
            assert x['before']['status']=='yes' and x['loss']['status'] in ('oversize','exhausted')
            assert x['explicit']==[n-1,n,134 if 'F2' in machine else 136]
            assert x['tried']<=field.CAP
    assert receipt('compare')['forms']==1511424
    parity()
    h=receipt('heads')
    assert len(h['data'])==99 and h['specs']==list(map(list,field.MENU))
    assert h['machines']==list(map(run.key,frames.MACHINES))
    for p,s in zip(h['data'],h['stats']):
        assert len(p['rows'])==176 and run.summary(p['rows'])==s
    print('Head null',Counter((s['latest'],s['dim'],s['top']) for s in h['stats']))
    l=receipt('late_null')
    assert len(l['cells'])==99 and all(len(p)==32 for p in l['cells'])
    assert all(len(r)==10 for p in l['cells'] for r in p)
    print('Suffix null',Counter(map(tuple,l['depth'])),l['stats'],l['extended'])
    zi=receipt('integer')
    assert len(zi['results'])==16
    certificates([v[-1] for v in zi['results'].values()])
    zt=receipt('tops')
    assert zt['summary']=={'8':82,'bad':1} and len(zt['tops']['66']['forbidden'])==9
    certificates([v['trials'][-1] for v in zt['tops'].values() if 'trials' in v])
    c=receipt('cuts')
    for q in (2,3):
        assert sum(v for k,v in c['total'].items() if k.startswith(f'{q}_largest'))==4*82**2
    print('Cuts',c['total'],c['patterns'],c['distinct'])
    z=receipt('logic')['cells']
    assert len(z)==32 and all(v['leaves']==v['replayed'] and v['status']=='no' for v in z.values())
    for name in ('selector_small','selector_tables','feature','partition2','partition3'):
        x=receipt(name)
        rows=x['cells']
        if name=='feature':
            assert len(rows)==32 and all(r['dimensions']=={'0':r['n']} for r in rows.values())
            print(name,len(rows),sum(r['n'] for r in rows.values()),
                  sum(r['dimensions'].get('0',0) for r in rows.values()))
        elif name.startswith('selector'):
            assert len(rows)==(40 if name=='selector_small' else 32)
            assert sum(r['status']=='cap' for r in rows.values())==(0 if name=='selector_small' else 10)
            print(name,len(rows),Counter(r['status'] for r in rows.values()),
                  sum(r.get('nodes',0) for r in rows.values()))
        else:
            print(name,len(rows),Counter(tuple(t['status'] for t in r['tests']) for r in rows.values()))
    delays = receipt('delays')['cells']
    assert len(delays)==16
    for v in delays.values():
        assert len(v['one'])==v['root'][0]-1
        assert [(a,b) for a,b,*_ in v['two']]==[(a,b) for a,r in enumerate(v['one'],1)
                                                 for b in range(a+1,r[0])]
        assert all(t[2]==72 and t[4]>=80 for t in v['two'])
    streams = receipt('streams')['cells']
    n=receipt('stream_replay')['tests']
    assert n['upper']==len(streams)==16 and n['negative']==sum(len(v['negative']) for v in streams.values())
    assert all(v['lower']==v['upper']==6 for v in streams.values())
    for q in (2,3):
        part=receipt('partition'+str(q))['cells']
        assert len(part)==8
        assert all([t['status'] for t in r['tests']]==['no','no'] for r in part.values())
        print('Grouping checks',q,len(part),sum(len(v['tests']) for v in part.values() if 'alias' not in v))
        # Confirm alias on rank suffixes by an explicit bijection.
        msgs=frames.inputs()
        paths={}
        for mac in frames.MACHINES:
            b,f,u=mac
            y,bad=frames.packet(frames.decks()[b],f,u,msgs)
            assert not bad
            paths[run.key(mac)]=[r[(14 if f=='F2' else 16):] for r in y]
        for k,r in part.items():
            if 'alias' in r:
                other=paths[r['alias']]
                pairs={(x,y) for a,b in zip(paths[k],other) for x,y in zip(a,b)}
                assert len(pairs)==len({x for x,y in pairs})==len({y for x,y in pairs})
    names='controls eye heads lags_controls lags_eye late_null integer tops cuts logic selector_small selector_tables feature partition2 partition3 delays streams stream_replay compare'.split()
    sizes=[(frames.OUT/(name+'.json')).stat().st_size for name in names]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('Bytes',sum(sizes),'largest',max(sizes))
    print({name:receipt(name)['seconds'] for name in names})


if __name__=='__main__':
    main()
