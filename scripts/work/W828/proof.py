"""Small standard-library proof for the minimum-area rectangle.
Use python3 -B scripts/work/W828/proof.py. No Eye answer or fit is needed.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"W753"))
import certificate as source

BASE=Path("results/work/W828")


def possible(rows,a,stats):
    # Store only next row suffixes and shifts due to the prior words.
    # No alphabet relationship is required from one ordinal to the next.
    def go(tails):
        if not tails:
            return True
        stats[0]+=1
        for d in range(82):
            letters=set()
            new=[]
            for row,shift in tails:
                marker=(d+shift)%82
                word,sep,rest=row.partition(bytes([marker]))
                letters.update((x-marker)%82 for x in word)
                if len(letters)>36:
                    break
                if rest:
                    h=sum(x-marker for x in word)
                    new.append((rest,a*h%82))
            else:
                if go(new):
                    return True
        return False
    return go([(row,0) for row in rows if row])


def main():
    start=time.process_time()
    receipt=json.loads((BASE/"cuts.json").read_text())
    # Only use the chosen rectangle and one shorter-prefix index. Prove the
    # actual rejection anew from digits, for all 36 histories and 82 slopes.
    (area,k,mask,h)=min((int(n)*z["min"][0],int(n),z["min"][1],z["min"][0])
                        for n,z in receipt["extrema"].items())
    assert k==bin(mask).count("1")
    packets=dict(source.packets())
    assert len(packets)==36 and set(packets)==set(receipt["names"])
    def cut(name,length):
        return [v[:length] for i,v in enumerate(packets[name]) if mask>>i&1]
    result={}
    for name in packets:
        stats=[0]
        rows=cut(name,h)
        for a in range(82):
            old=stats[0]
            assert not possible(rows,a,stats)
            assert (stats[0]-old)*82<=2_000_000
        result[name]=stats[0]
    short,=[q for m,t,status,q,*rest in receipt["cells"]
            if m==mask and t==h-1 and status==1]
    label=receipt["names"][short//82]
    assert possible(cut(label,h-1),short%82,[0])
    out=dict(area=area,mask=mask,h=h,panels=[x for i,x in enumerate(source.LABELS) if mask>>i&1],
             nodes=result,branches=sum(result.values())*82,shorter=[label,short%82],
             cpu=time.process_time()-start)
    print(out)
    if "--save" in sys.argv:
        (BASE/"proof.json").write_text(json.dumps(out,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
