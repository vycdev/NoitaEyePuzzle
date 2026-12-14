"""Cross-panel necessary conditions. Aggregate counts, no recovery."""
from itertools import product
import json
import subprocess
from time import monotonic
from main import ALPHABET, KEYS, OUT, TMP, eyes, books, transform
from distance import PALETTES


def frontier(packet,depth,swap):
    args=[depth,swap]+[row[t] for t in range(depth) for row in packet]
    data=subprocess.check_output([str(TMP/"shared")],text=True,input=" ".join(map(str,args))+"\n")
    cap1,cap2,work1,work2,*v=map(int,data.split())
    return dict(caps=[cap1,cap2],work=[work1,work2],widths=v[::2],counts=v[1::2])


def tiny(sw):
    a,b=KEYS[0][::-1 if sw else 1]
    packet=[[5,48]]*9
    choices=list(product(set(a),set(b)))
    expected=0
    for (u,v),(s,t) in product(choices,repeat=2):
        x=transform(packet[0],(u+s,v+t,"X"),True)[0]
        expected+=max(x)<30
    result=frontier(packet,2,sw)
    assert result["counts"][-1]==expected and not any(result["caps"])
    return expected


def columns(packet,S):
    hist=[[66,66]+p for p in packet]
    results=[]
    for sw in (0,1):
        a,b=KEYS[0][::-1 if sw else 1]
        taps=list(product([ord(c)-64 for c in sorted(set(a))],[ord(c)-64 for c in sorted(set(b))]))
        sizes=[]
        for t in range(max(map(len,packet))):
            triples=[row[t:t+3] for row in hist if t+2<len(row)]
            size=sum(all((y-p*u-q*v)%83 in S for p,q,y in triples) for u,v in taps)
            permitted=set(taps)
            for p,q,y in triples:
                offsets={(y-x)%83 for x in S}
                permitted &= {(u,v) for u,v in taps if (p*u+q*v)%83 in offsets}
            assert len(permitted)==size
            sizes.append(size)
        results.append(sizes)
    return results


def main():
    start=monotonic()
    packet=eyes()[2]
    control={}
    for sw,(lang,book) in enumerate(books()):
        x=[list(map(ALPHABET.index,text[:len(row)])) for row,text in zip(packet,book)]
        a,b=KEYS[0][::-1 if sw else 1]
        dx=frontier([transform(r,(a,b,"X"),False)[0] for r in x],24,sw)
        assert not any(dx["caps"]) and len(dx["counts"])==24 and dx["counts"][-1]>0
        dy=columns([transform(r,(a,b,"Y"),False)[0] for r in x],PALETTES[0])
        assert min(dy[sw])>0
        control[lang]=dict(tiny=tiny(sw),X=dx,Y_min=min(dy[sw]))
    result=dict(control=control)
    result["X"]=[frontier(packet,24,s) for s in (0,1)]
    print(result["X"],flush=True)
    result["Y"]={len(S):columns(packet,S) for S in PALETTES}
    for size,(a,b) in result["Y"].items():
        print(size,a.count(0),b.count(0),sum(x==y==0 for x,y in zip(a,b)))
    result["seconds"]=monotonic()-start
    print(result["seconds"])
    (OUT/"shared.json").write_text(json.dumps(result)+"\n")


if __name__=="__main__":
    main()
