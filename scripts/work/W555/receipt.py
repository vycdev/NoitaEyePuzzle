"""Check compact records against sealed files, independently recount and pin outputs."""
from collections import Counter
import pysat
from trial import G,R,S,read,write,utc,pin
from replay import seals
from ft1578_runtime import verify
from decide import backward


def recount(h,base,out):
    d=read(out/'scores.json')
    assert d['sealed']==seals(base,out)
    counts=Counter()
    sets={name:[] for name in ['offered','unique','narrow','first']}
    for i,r in d['rows'].items():
        pair=r['pair']
        gen=read(R/'replay.json')['rows'][i]['generator']
        assert r['offers']==read(base/'filter'/pair/'out.json')
        rank=None
        widths={}
        for offer,curve in zip(r['offers'],r['horizons'],strict=True):
            for field in ('opening','decoy'):
                v=offer[field]
                assert v['sat']['verdict']==v['graph']['verdict']!='UNKNOWN'
                if field=='decoy':
                    assert v['sat']['verdict']=='UNSAT'
            if offer['move']==gen:
                rank=offer['index']
            first=min([int(j) for j,t in curve.items() if t=='UNSAT'],default=31)
            counts[str(first) if first<=30 else 'kept']+=1
            if first==31:
                widths[offer['index']]=sum(j!=v for j,v in enumerate(offer['move']))
        assert rank==r['rank'] and sorted(widths)==r['keep']
        if rank:
            sets['offered'].append(int(i))
            assert rank in widths
        if rank==1:
            sets['first'].append(int(i))
        if len(widths)==1:
            assert rank in widths
            sets['unique'].append(int(i))
        if widths:
            selected=[j for j,k in widths.items() if k==min(widths.values())]
            if len(selected)==1:
                assert selected==[rank]
                sets['narrow'].append(int(i))
    assert len(sets['unique'])==d['counts']['unique_correct']
    return dict(sets={k:sorted(v) for k,v in sets.items()},counts=counts)


def proof():
    # Replay every exclusion certificate from the archived deck and move.
    # Split the prefix grid into 7^4 by 7^5. A row is a bitset of still
    # uncovered columns. Subtract the union of lower orthants exactly.
    from itertools import product
    rows=list(product(range(7),repeat=4))
    cols=list(product(range(7),repeat=5))
    d=read(R/'refit.json')
    live=[(1<<len(cols))-1]*len(rows)
    scores=read(R/'scores.json')['rows']
    for w in read(R/'minimum.json')['proofs']+d['proofs']:
        group,j=w['tag'].split('.')
        r=scores[group]
        assert int(j) not in r['keep']
        p,m=read(G/'filter'/r['pair']/'in.json')
        c=w['matches']
        clipped={f:[s[:24+k] for s,k in zip(t,c,strict=True)] for f,t in p.items()}
        backward(clipped,m[int(j)-1]['move'],w['witness'])
        a,b,e,f,g=c[4:]
        mask=sum(1<<idx for idx,(v,x,y,z,t) in enumerate(cols)
                 if v<=a and x<=b and y<=e and z<=f and t<=g)
        for idx,(v,x,y,z) in enumerate(rows):
            if v<=c[0] and x<=c[1] and y<=c[2] and z<=c[3]:
                live[idx]&=~mask
    masks=[sum(1<<j for j,c in enumerate(cols) if sum(c)<=budget) for budget in range(31)]
    cost=d['lower']
    assert all(not x or sum(row)>=cost or not (x&masks[cost-1-sum(row)]) for row,x in zip(rows,live))
    assert sum(d['best'])==d['upper']==cost
    return dict(grid=len(rows)*len(cols),lower=cost,excluded=len(rows)*len(cols)-sum(x.bit_count() for x in live))


def main():
    summary={h:recount(h,G if h==24 else G/str(h),R if h==24 else R/str(h)) for h in (24,27,30)}
    for stage in ['slide','reverse']:
        for spec in read(R/(stage+'_freeze.json'))['pins']:
            verify(spec)
        seal=read(R/(stage+'_seal.json'))
        verify(seal.get('pin') or seal['result'])
    grid=proof()
    bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'bulk.json',bulk)
    compact=[pin(p) for p in sorted(R.rglob('*')) if p.is_file() and p.name!='receipt.json']
    write(R/'receipt.json',dict(utc=utc(),arms=summary,proof=grid,files=compact,pysat=pysat.__version__,
                                scripts=[pin(p) for p in sorted(S.rglob('*.py'))]))
    sizes=[p['bytes'] for p in compact]+[(R/'receipt.json').stat().st_size]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(summary,grid,len(sizes),max(sizes),sum(sizes),len(bulk))


if __name__=='__main__':
    main()
