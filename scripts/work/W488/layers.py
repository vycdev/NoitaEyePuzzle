"""Palette exceptions using disjoint batches and frequency layers."""
import time
import json
import subprocess
from collections import Counter, defaultdict
from screen import MENU, OUT, data, verses, decode, h, ABC


def counts(packet,arm,repeat):
    k,s,b=arm
    m=len(k)
    cells=defaultdict(Counter)
    truth=defaultdict(Counter)
    for c in packet:
        ref=h.strands(c,*arm)
        x=decode(c,'A'*m,s,b)
        for t in range(3*m,len(c)):
            i=k[t%m] if repeat else t%m
            tag=(i,(t//m)%2 if s>0 else 0) if b!='C' else ('C',0)
            cells[tag][x[t]]+=1
            truth[tag][ABC.index(ref[t])]+=1
    for tag,hist in cells.items():
        assert any({(v+d)%83:n for v,n in hist.items()}==truth[tag] for d in range(83))
    return cells


def tasks(hist):
    total=0
    for level in range(1,1+max(max(r.values()) for r in hist.values())):
        groups={k:{v for v,n in r.items() if n>=level} for k,r in hist.items()}
        order=sorted(filter(groups.get,groups),key=lambda k:(-len(groups[k]),k))
        for j in range(0,len(order),5):
            batch=order[j:j+5]
            total+=sum(len(groups[k]) for k in batch)
            yield level,batch,[groups[k] for k in batch]
    assert total==sum(sum(r.values()) for r in hist.values())


def main():
    start=time.perf_counter()
    actual=data()[2]
    items=[]
    control=0
    for src in [v[:900] for v in verses()]+[None]:
        for arm in MENU:
            packet=actual if src is None else [h.encrypt(src,*arm)]
            for rep in [False,True]:
                records=list(tasks(counts(packet,arm,rep)))
                feed=[]
                for level,batch,groups in records:
                    feed.append(str(len(batch)))
                    feed.extend(''.join('1' if v in r else '0' for v in range(83)) for r in groups)
                result=subprocess.check_output(['generated/work_W488/layers'],
                            input='\n'.join(feed)+'\n',text=True)
                widths=list(map(int,result.splitlines()))
                assert len(widths)==len(records)
                if src:
                    assert max(widths)<=len(set(src))
                    control+=len(widths)
                    continue
                forced=[sum(max(0,d-k) for d in widths) for k in (30,45)]
                print(arm,rep,max(widths),forced,flush=True)
                items.append(dict(arm=arm,repeat=rep,width=max(widths),forced=forced,
                                  batches=[[l,b,w] for (l,b,_),w in zip(records,widths)]))
    (OUT/'layers.json').write_text(json.dumps(items)+'\n')
    print(control,sum(len(r['batches']) for r in items),time.perf_counter()-start)


if __name__=='__main__':
    main()
