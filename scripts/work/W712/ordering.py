"""Nonrandom access patterns. No execution of fetched text."""
import itertools
import json
import time
from pathlib import Path
from check_sources import source,files
from deal import LABELS,eyes,compare
from history import R,save,heads


def memo():
    prior=json.loads(Path('results/purho_card_magic_20261023/MEMOBIN.json').read_text())['decks']
    reports={}
    for (p,b),cs in files('MemoBinTester').items():
        if not p.startswith('workdir/') or heads['MemoBinTester'] not in cs:
            continue
        cards=source(b).splitlines()
        deck=[int(t[:2] not in ('ri','pa')) for t in cards]
        n=len(cards)
        def values(triple):
            return [sum(deck[(i+k)%n]<<r for r,i in enumerate(triple)) for k in range(8)]
        helpers=0
        tried=0
        for triple in itertools.combinations(range(n),3):
            tried+=1
            if len(set(values(triple)))==8:
                helpers+=1
        report=dict(cards=n,distinct_cards=len(set(cards)),red=sum(deck),example_0_7_15=values((0,7,15)),
                    offset_triples_tested=tried,zero_duplicate_helpers=helpers)
        assert all(prior[Path(p).name][k]==v for k,v in report.items())
        reports[p]=report
    assert len(reports)==3
    return reports


def pages(counts,request,cap):
    # Batch selection is by total copies. Layout enumerates source data with a membership filter.
    blocks=[[]]
    used=0
    for i in request:
        if i>=len(counts):
            break
        if used+counts[i]>cap:
            blocks.append([])
            used=0
        blocks[-1].append(i)
        used+=counts[i]
    return [[i for i,k in enumerate(counts) if i in block for _ in range(k)] for block in blocks]


def grids(counts,w,h):
    result=[[]]
    for i,k in enumerate(counts):
        for _ in range(k):
            result[-1].append(i)
            if len(result[-1])==w*h:
                result.append([])
    return result


def test_order(items,c0):
    flat=sum(items,[])
    windows=[flat[i:i+9] for i in range(len(flat)-8)]
    return dict(sizes=list(map(len,items)),first=compare(flat[:9],c0),slots=compare(flat[74:83],c0),
                windows=len(windows),hits=windows.count(c0),best=max((sum(a==b for a,b in zip(w,c0))
                for w in windows),default=None))


def historical(c0,px):
    # Early prototypes repeat a supplied list to fill a page, then use fixed page groups.
    out={}
    for mode in ('origin','margin','spaced','tight'):
        size=1
        for full,card in [(21.,6.3),(29.7,8.8)]:
            start=0 if mode=='origin' else px(1.)
            limit=px(full)-(px(card) if mode in ('spaced','tight') else 0)
            step=px(card)+px({'origin':1.,'margin':1.,'spaced':.1,'tight':.02}[mode])
            size*=len(range(start,limit,step))
        page=[LABELS[k%83] for k in range(size)]
        assert page==LABELS[:size]
        out[mode]=test_order([page],c0)
    # Preserve pre-grouped sets of three in file order. The 83-label supply extends
    # only as far as the source requests. No page reordering is inferred.
    for sel in [[0],[5,6,7],[0,1,2,3,4],[5]]:
        parts=[LABELS[3*i:3*i+3] for i in sel]
        printed=[[part[i%len(part)] for i in range(9)] for part in parts]
        assert printed==[p*3 for p in parts]
        out[str(sel)]=test_order(printed,c0)
    sparse=[8,13,18,19,24,25,26,27,28,29,30,31]
    actual=pages([1]*83,sparse,9)
    assert actual==[sparse[:9],sparse[9:]]
    out['sparse']=test_order(actual,c0)
    out['sparse']['pages']=actual
    # In 5de579d the guard follows the read, and only breaks the inner loop.
    selected=pages([1]*83,[10,11],9)[0]
    pos=0
    try:
        for y in range(3):
            for x in range(3):
                selected[pos]
                pos+=1
                if pos>=len(selected):
                    break
    except IndexError:
        assert (y,x,pos)==(1,0,2)
        out['short']={'requested':selected,'index_out_of_bounds_at':[y,x,pos]}
    assert 'short' in out
    return out


def main():
    c0,_=eyes()
    small=0
    for n in range(1,7):
        for indices in itertools.permutations(range(n)):
            for cap in range(1,n+1):
                blocks=pages([1]*n,indices,cap)
                assert blocks==[sorted(indices[i:i+cap]) for i in range(0,n,cap)]
                small+=1
    counts=[1]*83
    layouts={}
    for w,h in [(3,3),(10,14),(4,6),(6,10)]:
        out=grids(counts,w,h)
        assert all(out[i//(w*h)][i%(w*h)]==i for i in LABELS)
        layouts[f'{w}x{h}']=test_order(out,c0)
    # Pinned Python settings and integer conversions, row-major x within y.
    px=lambda cm:int(300.*(cm*0.393700787))
    a4=[len(range(px(1.),px(full)-px(card),px(card)+px(.02)))
        for full,card in [(21.,6.3),(29.7,8.8)]]
    assert a4==[3,3]
    for end in [99,100,999]:
        py=pages(counts,range(end),9)
        assert py==[LABELS[i:i+9] for i in range(0,83,9)]==grids(counts,3,3)
    print('layouts',layouts,'tiny',small)
    native=memo()
    print('memo',native)
    save(R/'ordering.json',dict(grid=layouts,a4=a4,py_order='3x3',small=small,memo=native,
        historical=historical(c0,px),
        demo83=[[i,(i+7)%83,(i+15)%83] for i in range(8)],
        all_possible_codes=sorted({x+2*y+4*z for x,y,z in itertools.product(range(2),repeat=3)})))


if __name__=='__main__':
    start=time.monotonic()
    main()
    print('elapsed',time.monotonic()-start)
