"""Full-size edge tests for the two independent primary search routines."""
import time
from itertools import product
from screen import OUT, RULES, NAMES, read_eyes, book, tape, code, scan, blank, prefix, pair_prefix, json
from replay import replay, census, positions


def pick(sections, lengths, rule, align, edge):
    for r,words in enumerate(sections,1):
        t,b,loc=tape(words,rule)
        for m in lengths:
            end=len(t)-m
            if end<=0:
                continue
            if edge=='internal':
                starts=sorted(range(1,end),key=lambda s:(abs(2*s-end),s))
            else:
                starts=[0 if edge=='start' else end]
            for s in starts:
                if align and not (s in b and s+m in b):
                    continue
                if edge=='internal' and not align and (s in b or s+m in b):
                    continue
                if len(set(t[s:s+m]))<83:
                    return r,t,b,loc,m,s
    raise AssertionError('missing control')


def main():
    before=time.monotonic()
    sections=book()
    lengths=list(map(len,read_eyes()))
    out=[]
    for rule,align,edge in product(RULES,[False,True],['start','end','internal']):
        r,t,b,loc,m,s=pick(sections,lengths,rule,align,edge)
        y=code(t[s:s+m])
        assert y[0]!=66
        j=max(i for i in range(m) if y[i] in y[:i])
        x,edges=replay([w for w,_ in sections[r-1]],rule)
        for bad in (False,True):
            if bad:
                y[j]=max(y)+1
            assert max(y)<83 and all(a!=c for a,c in zip(y,y[1:]))
            assert prefix(t,s,code(y))==pair_prefix(t,s,y)[0]==(j if bad else m)
            both=[blank(),blank()]
            scan(t,b,loc,r,[y],{NAMES[0]:both})
            masks=[0,0]
            for h,u,v in census(x,edges,y,{}):
                if u>>s&1:
                    assert h==(j if bad else m)
                if h==m:
                    masks=[u,v]
            for rec,mask in zip(both,masks):
                assert rec['hits']==[[r,p] for p in positions(mask)]
            assert ([r,s] in both[int(align)]['hits'])!=bad
        out.append([rule,align,edge,r,m,s,j])
    assert len(out)==24
    stats={'cases':out,'seconds':time.monotonic()-before}
    (OUT/'controls.json').write_text(json.dumps(stats,indent=1)+'\n')
    print(stats['seconds'])

if __name__=='__main__':
    main()
