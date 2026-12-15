"""Standard library replay of the uncompressed 37-value case. Only CSV input."""
import sys
import time
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"W753"))
import certificate as source

BASE=Path("results/work/W828")


def possible(rows,n,cap,deadline):
    @lru_cache(None)
    def rules(group):
        alternatives=set()
        for b in range(n):
            sep=bytes([b])
            letters=0
            buckets=defaultdict(list)
            for row in group:
                word,_,rest=row.partition(sep)
                for x in word:
                    letters|=1<<((x-b)%n)
                if rest:
                    buckets[word].append(rest)
            if source.count(letters)<=cap:
                children=tuple(tuple(v) for v in buckets.values() if len(v)>1)
                alternatives.add((letters,children))
        return sorted(alternatives)

    attempts=0
    def go(groups,used):
        nonlocal attempts
        if not groups:
            return True
        best=None
        for i,group in enumerate(groups):
            viable=[(used|mask,children) for mask,children in rules(group)
                    if source.count(used|mask)<=cap]
            if not viable:
                return False
            if best is None or len(viable)<len(best):
                best,index=viable,i
        for mask,children in best:
            if attempts>=2_000_000 or (attempts%1024==0 and time.process_time()>deadline):
                raise TimeoutError
            attempts+=1
            if go(groups[:index]+groups[index+1:]+children,mask):
                return True
        return False

    try:
        ok=go((tuple(rows),),0)
    except TimeoutError:
        ok=None
    return ok,attempts


def main():
    start=time.process_time()
    for cap,want in [(1,False),(2,True)]:
        assert possible([bytes([j,j]) for j in range(3)],3,cap,start+5)[0] is want
    records={}
    for name,rows in source.packets():
        records[name]=possible(rows,82,37,start+34)
    out=dict(cells=records,cpu=time.process_time()-start)
    print(out)
    if "--save" in sys.argv:
        (BASE/"boundary.json").write_text(json.dumps(out,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
