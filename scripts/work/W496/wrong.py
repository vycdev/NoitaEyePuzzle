"""One-node relabels that respect every supplied fork."""
from transfer import TRIE,DEPTHS,ORDER,t,OUT,Counter,perf_counter
from replay import evaluate,packet
from study import chart


def grade(index):
    p,key=packet(index)
    st,src,rows,keep,ids=evaluate(p,key,True,True)
    base=list(p['classes'])
    nodes={}
    for i in range(225):
        clock=i%25
        nodes.setdefault((clock,TRIE[clock][i//25]),[]).append(i)
    assert len(nodes)==116
    wrong=set()
    for cells in nodes.values():
        for name in range(27):
            if name==base[cells[0]]:
                continue
            alt=base.copy()
            for i in cells:
                alt[i]=name
            if any(alt[25*a+d]==alt[25*b+d] for (a,b),d in DEPTHS.items()):
                continue
            pat=t.canonical(alt)
            if pat!=bytes(base):
                wrong.add(pat)
    candidates=Counter(t.canonical(row) for row in rows.tolist())
    assert candidates[bytes(base)]==int(keep.sum())
    record=dict(rune=p['rune'],wrong=len(wrong),matching=sum(candidates[a] for a in wrong))
    for k in (12,49):
        cells=ORDER[:k]
        original=chart(base,cells)
        projections=Counter(chart(x,cells) for x in wrong)
        blind=projections.pop(original,0)
        observed=Counter()
        for x,n in candidates.items():
            observed[chart(x,cells)]+=n
        record[str(k)]=dict(blind=blind,changed=len(wrong)-blind,distinct=len(projections),
              compatible=sum(x in observed for x in projections),
              hits=sum(observed[x] for x in projections),
              full_hits=sum(candidates[x] for x in wrong if chart(x,cells)!=original))
    return record


if __name__=='__main__':
    start=perf_counter()
    records=[]
    for name in ('train','test'):
        for r in t.load(OUT/(name+'.json'))['records']:
            a=grade(r['index'])
            print(a['rune'],a['matching'],flush=True)
            records.append(a)
    t.save(OUT/'wrong.json',dict(records=records,seconds=perf_counter()-start))
