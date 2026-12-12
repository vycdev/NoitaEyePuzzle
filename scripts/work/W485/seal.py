from common import *

def rank(c,raw,master,arm):
    spans=structure(raw)
    scores=paths(spans)
    assert scores==boolean(spans)
    kept,steps=direct(c,margin(raw))
    groups=defaultdict(list)
    for e,v in spans.items(): groups[stratum(max(v))].append(e)
    chosen,ranking=pick(groups,scores,kept,arm,master)
    rows=[[st,*e,scores[e],int(e in kept),int(e in chosen)]
          for st,edges in ranking.items() for e in edges]
    return dict(master=master,arm=arm,raw=raw,steps=steps,rows=rows)

def main():
    start=time.monotonic()
    controls()
    books=[book(l) for l in ('EN','FI')]
    det=s.Detector(WORK)
    alt=distance_detector()
    out=[]
    for i in range(48):
        master=BASE+i
        _,_,arms=s.twins(books[i%2],master)
        for (c,_,_),arm in zip(arms,['plant','twin']):
            raw=list(map(list,det(c)))
            assert raw==alt(c)
            out.append(rank(c,raw,master,arm))
    seal=save(WORK/'rank.json',out)
    print(seal)
    save(OUT/'seal.json',dict(rank=seal,n=len(out),controls=True,pins=s.pins,
                              lengths=list(map(len,books)),seconds=time.monotonic()-start))

if __name__=='__main__': main()
