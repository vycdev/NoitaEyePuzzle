"""Keep direct coordinates for the N3 runs and verify the two null summaries."""
from common import *
import source_replay as SR
import main
import matching as M
import verify
import json
from time import perf_counter


def run():
    start=perf_counter()
    plan=SR.header()
    rows=[]
    table=defaultdict(Counter)
    graphs=[]
    for i in range(99):
        r=selection.split(SR.labels(stream("N3",i),plan))
        hits=scan(r)
        # Compare with explicit conflicting-position enumeration on all nulls.
        framed=[b" "+s for s in r]
        assert list(verify.rediscover(framed))==[list(h) for h in hits]
        plain,inside=choose(r,hits)
        if hits:
            assert verify.retain(framed,hits,False)==set(I.runs(plain))
            assert verify.retain(framed,hits,True)==set(I.runs(inside))
            rows.append(dict(index=i,hits=hits,plain=main.table(plain),interior=main.table(inside)))
        for k,edges in (("plain",plain),("interior",inside)):
            table[k].update(packets=1,nonempty=int(bool(edges)),hits=len(hits),
                            pairs=len(edges),runs=len(list(I.runs(edges))))
        r=selection.split(SR.labels(stream("matching","N3",i),plan))
        flags=M.links(r)
        if any(flags.values()):
            graphs.append(dict(index=i,edges=[[p,q,v] for (p,q),v in flags.items() if v]))
    data=json.loads((OUT/"decision.json").read_text())["n3"]
    for k in table:
        assert data[k]==dict(table[k])
    assert len(graphs)==99-json.loads((OUT/"matching.json").read_text())["controls"]["either"]["0"]
    save("n3.json",dict(primary_nonempty=rows,pairing_nonempty=graphs,seconds=round(perf_counter()-start,3)))
    for row in rows:
        print(row["index"],row["hits"],[(row[k]["runs"],row[k]["shared"]) for k in ("plain","interior")])


if __name__=="__main__":
    run()
