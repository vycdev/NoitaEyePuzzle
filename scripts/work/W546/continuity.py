"""Direct, short-circuit replay with public text starts, no Eye data."""
import json
from time import perf_counter
from math import prod
from audit import A,labels,lookup,out
from verse import BOOKS,runos,LENS,OFFSET

def panel_counts(raw,enc,rivals):
    horizons=sorted(LENS)
    live={length:set() for length in horizons}
    tied={name:set() for name in rivals}
    for start in range(len(raw)-96):
        prev=66
        t=0
        for c in raw[start:start+135]:
            if c==255:
                break
            v=enc[t][c]
            if v==prev:
                break
            prev=v
            t+=1
        for length in horizons:
            if length>t:
                break
            live[length].add(start)
        if t==135:
            s=raw[start:start+135]
            for name,allowed in rivals.items():
                for j in range(135):
                    if not allowed[j][s[j]]:
                        break
                else:
                    tied[name].add(start)
    return live,tied


def run():
    before=perf_counter()
    saved=json.loads((out/'verse.json').read_text())
    tables={label:lookup(label)[:135] for label in labels}
    report={}
    for book in BOOKS:
        ref=saved[book[0]]['counts']
        texts=[bytes(A.find(c)%256 for c in text) for text in runos(*book)]
        report[book[0]]={}
        for label in labels:
            enc=[[col.index(c) for c in A[:29]] for col in tables[label]]
            rivals={}
            for name,cols in tables.items():
                if name!=label:
                    rivals[name]=[[col[x].isalpha() or col[x]==' ' for x in codes]
                                  for codes,col in zip(enc,cols)]
            counts=[0]*9
            tie_count={name:0 for name in rivals}
            complete=ambiguous=all_ties=0
            for raw in texts:
                live,tied=panel_counts(raw,enc,rivals)
                union=set().union(*tied.values())
                all_ties+=len(union)
                for name,starts in tied.items():
                    tie_count[name]+=len(starts)
                candidates=live[LENS[0]].copy()
                offset=0
                for i,n in enumerate(LENS):
                    counts[i]+=len(live[n])
                    if i:
                        candidates={a for a in candidates if a+offset in live[n]}
                    offset+=n
                complete+=len(candidates)
                ambiguous+=sum(a+OFFSET in union for a in candidates)
            assert [complete,ambiguous]==ref['1018'][label][2::2]
            assert [counts[4],all_ties]==ref['135'][label][2::2]
            ties={k:v for k,v in tie_count.items() if v}
            print(book[0],label,counts,ties,complete,ambiguous,flush=True)
            report[book[0]][label]=dict(counts=counts,legal_product=prod(counts),
                tied_product=prod(counts)//counts[4]*all_ties,rivals=ties)
    (out/'continuity.json').write_text(json.dumps(report,indent=2)+'\n')
    print(perf_counter()-before)

if __name__=='__main__':
    run()
