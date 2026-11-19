"""Independent near-spacing counts for whole-line placements."""
from collections import Counter
import json
from rm1478_core import OUT, WORK, MODES, read, write, clock
from rm1478_run import documents, scope, surface


def main():
    docs = documents()
    windows, geometry, _ = scope()
    design = read(OUT/"DESIGN.json")
    adjacent = Counter()
    for doc in docs:
        for m in range(3):
            _, lines = surface(doc,m)
            lengths = [len(text) for _,text in lines]
            for n,k in zip(lengths,lengths[1:]):
                if 23 <= n <= 36 and 23 <= k <= 36:
                    adjacent[doc["family"],m,n,k] += 1
    totals = Counter()
    rows = []
    for g,(selection,a,b,body,n,k,delta,blocked) in enumerate(geometry):
        if blocked:
            continue
        for f,m,left,right in adjacent:
            dleft,dright = left-n,right-k
            dgap = (left+int(m != 0))-delta
            # Make a single elementary ±1/2 difference at a time.
            if 1 <= abs(dgap) <= 2 and (dleft,dright) == (0,0):
                axis,value = "start_delta",dgap
            elif dgap == 0 and dright == 0 and 1 <= abs(dleft) <= 2:
                axis,value = "first_length",dleft
            elif dgap == 0 and dleft == 0 and 1 <= abs(dright) <= 2:
                axis,value = "second_length",dright
            else:
                continue
            count = adjacent[f,m,left,right]
            row = [g,f,MODES[m],axis,value,count]
            rows.append(row)
            totals[design["sets"][selection],MODES[m],axis,value] += count
    write(OUT/"NEAR_SPACING.json",dict(
        rule="Exactly one projected length or start delta differs by one or two units. Whole consecutive lines and pairwise compatible windows only.",
        rows=rows, totals=[[*k,v] for k,v in sorted(totals.items())]),compact=True)
    clock("1_near_spacing_recount", nonzero_near_rows=len(rows))


if __name__ == "__main__":
    main()
