"""Re-enumerate by recursive suffix offsets from the end of each panel."""
from replay import OUT,rebuild,WORDS
from collections import Counter
import json,time
from pathlib import Path

def shifts(parts,extras,r=0):
    if not parts:
        yield []
        return
    for gap in range(extras[-1]+1):
        for prefix in shifts(parts[:-1],extras[:-1],r+parts[-1]+gap):
            yield prefix+list(range(r+parts[-1]-1,r-1,-1))

def main():
    start = time.monotonic()
    report = json.loads((OUT/"gaps.json").read_text())
    B = rebuild()
    counts = []
    for h,(parts,extras) in enumerate([([13,7,7,14],[0,1,2,1]),
                            ([6,6,10,6,6,6],[0,1,1,2,1,1]),
                            ([6,6,10,4,2,5,10],[0,1,1,2,2,1,1])]):
        assert sum(parts)==len(WORDS[h])
        c = Counter()
        layouts = list(shifts(parts,extras))
        for seq in layouts:
            for k,b in B.items():
                for end in range(len(b)-1,seq[0]-1,-1):
                    w = [b[end-i] for i in seq]
                    # Require an explicit contradiction to H in each local placement.
                    assert any(WORDS[h][j]!=WORDS[h][w.index(rank)] for j,rank in enumerate(w))
                    c[k,end-seq[12 if h else 0]]+=1
        assert report["single"][h]==[len(layouts),sum(c.values()),0,0]
        counts.append(c)
    A = json.loads(Path("results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())["rows"]
    for h in (1,2):
        alln = sum(sum(v for (l,x),v in counts[0].items() if l==k)*
                   sum(v for (l,x),v in counts[h].items() if l!=k) for k in B)
        n = 0
        for row in A:
            legs = [[(k,x) for x in range(i,j)] for k,(i,j) in zip(row["bodies"],row["coordinates"])]
            for a,b in zip(*legs):
                n += counts[0][a]*counts[h][b]+counts[h][a]*counts[0][b]
        assert report[str(h)]=={"A":[n,0,0,0,0],"all":[alln,0,0,0,0]}
    out = dict(confirmed=sum(sum(c.values()) for c in counts),seconds=time.monotonic()-start)
    print(out)
    (OUT/"check_gaps.json").write_text(json.dumps(out)+"\n")
if __name__=="__main__":
    main()
