"""Palette-index comparisons for the two CardBackGenerator callers."""
import time
from history import R,save
from streams import PM,f,setup
from deal import S,compare,eyes,ref,more
from recording import args


def room(revised,c0):
    # Function-local CLGMRandom reset on every call. Config defaults except the imposed S.
    pm=PM(S)
    colors=list(range(83))
    provisional=[]
    final=[]
    for base in (0,1,1,2):
        provisional.append(pm.integer(0,82))
        final.append(colors[base])
    for i in range(5):
        for off in (1,2,3,0):
            provisional.append(pm.integer(0,82))
            delta=pm.integer(0,3) if revised else 0
            final.append(colors[(i+off+delta)%83])
    # Independent by output ordinal and absolute draw index.
    xs=more(S,44 if revised else 24)
    for k,j in enumerate(provisional):
        step=k+max(0,k-4)*int(revised)
        assert j==ref.pick(xs[step],82,'T')
        if k>=4:
            expected=k//4-1+(k+1)%4
            if revised:
                expected+=ref.pick(xs[step+1],3,'T')
            assert final[k]==expected
    return dict(revised=revised,provisional=provisional,visible=final,
        first=compare(final[:9],c0),unused=compare(provisional[:9],c0),end=pm.marker(),draws=pm.trace)


def stripes(pm,c0):
    # The R key uses the global generator. DoStripes creates a local, but draws nothing from it.
    start=pm.marker()
    base=pm.integer(0,256)
    stored=[base+pm.integer(0,10) for _ in range(9)]
    lengths=[pm.real(10,200) for _ in range(9)]
    count=pm.integer(1,9)
    pos=f(0)
    palette=list(range(83))
    shown=[]
    while pos<662:
        for i in range(count):
            shown.append(palette[stored[i]%83])
            pos=f(pos+f(lengths[i]*1))
            if pos>=662:
                break
    assert len(shown)<=67 and pm.n-start[0]==20
    # Second route in integer units of 2^-83 and from absolute positions in the PM sequence.
    x=more(start[1],20)
    colors=[(ref.pick(x[0],256,'T')+ref.pick(u,10,'T'))%83 for u in x[1:10]]
    assert colors==[s%83 for s in stored]
    m=ref.pick(x[-1],8,'T')+1
    assert m==count
    position=0
    check=[]
    for step in range(67):
        i=step%m
        check.append(colors[i])
        position=ref.rn(position+int(lengths[i]*ref.UNIT),24)
        if position>=662*ref.UNIT:
            break
    assert check==shown and position==int(pos*ref.UNIT)
    return dict(start=start,finish=pm.marker(),base=base,stored=stored,indices=colors,
                lengths=lengths,count=count,visible=shown,stored_cmp=compare(stored,c0),
                indices_cmp=compare(colors,c0),visible_cmp=compare(shown[:9],c0))


def main():
    c0,_=eyes()
    rooms=[room(r,c0) for r in (False,True)]
    for row in rooms:
        assert row==room(row['revised'],c0)
        print('room',row['revised'],row['provisional'][:9],row['visible'][:9],row['end'][:2])
    tests=[]
    for n in (2,0):
        pm=PM(args(n)[0])
        timer=setup(pm,True)
        a,b=stripes(pm,c0),stripes(pm,c0)
        tests.append(dict(undo=n,timer=timer,first=a,second=b,trace=pm.trace))
        for r in (a,b):
            print(n,r['base'],r['indices'],r['count'],r['visible'],r['finish'][:2])
    # A universal constraint for this handler on an identity palette.
    counts=[sum((x-base)%83<=10 for x in c0) for base in range(257)]
    span=83-max((y-x)%83 for x,y in zip(sorted(c0),sorted(c0)[1:]+[min(c0)]))
    assert span==min(max((x-i)%83 for x in c0) for i in range(83))
    print('max covered',max(counts),'min arc',span)
    save(R/'palette.json',dict(rooms=rooms,stripes=tests,all_base_counts=counts,
                             minimum_span=span,palette='identity83, with replacement'))


if __name__=='__main__':
    start=time.monotonic()
    main()
    print('elapsed',time.monotonic()-start)
