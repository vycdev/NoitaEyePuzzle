"""Full, unshortened replay of the three visible changes in Follow-up 15."""
from collections import Counter
from ctypes import c_ubyte,c_int
import json
from operator import itemgetter
from time import perf_counter

from necessity import (LATE,BASE,V,W,fast,restoration,visible,text,metrics,scan,
                       check_one,rng_for,save,precheck)
from inputs import OUT
from rediscover import conditions,native,packet,implied,components


def audit(data,tx,A,act,tests,lab,arrows):
    s=data[:83]
    moves=[]
    for i,j in zip(data[83:83+A],data[113:113+A]):
        r=s[:]
        r[i],r[j]=r[j],r[i]
        moves.append(itemgetter(*r))
    key={"slots":list(range(A)),"U":moves}
    rows=[V.encode("NC"+str(act),key,t,W.D[:],W.D,None)[0] for t in tx]
    raw=[[-1]+r for r in rows]
    assert all(visible(raw,tests))
    needs=conditions(arrows,raw)
    args=packet(LATE,lab,needs)
    # This route knows the actual graph only, not the special cut costs.
    four=not native(*args,1)
    assert four==bool(data[-1]&8)
    if four:
        hits=scan(rows)
        obs=metrics(hits)
        assert check_one(b"".join(map(bytes,rows)),[list(obs),list(map(list,hits))])==obs
        assert bool(data[-1]&16)==all(x>=y for x,y in zip(obs,(12,3,4)))
        return raw,hits


def replay_group(tag,lang,expected):
    tests=restoration(tag)
    A=len(W.TEXT[lang][1])
    rng=rng_for("restoration",tag,lang)
    streams={a:rng_for("restoration",tag,lang,a) for a in (50,100)}
    out={a:Counter() for a in streams}
    buf=(c_ubyte*(256*144))()
    lab=components(LATE)
    arrows=implied(lab)
    for i in range(4096):
        tx=text(tag,lang,rng)
        data=b"".join(bytes(t) for t in tx)
        for act,rs in streams.items():
            hist=(c_int*20)()
            n=fast(data,A,act,int(tag[1]),rs.getrandbits(64),2,hist,buf)
            assert n==hist[17]
            for j in range(n):
                audit(buf[144*j:144*(j+1)],tx,A,act,tests,lab,arrows)
            out[act].update(dict(need4=hist[8],v7=n,visible_need4=hist[18],visible_redetect=hist[19]))
    for a,d in out.items():
        assert all(expected[str(a)]["counts"][key]==v for key,v in d.items())
    print(tag,lang,out,flush=True)
    return out


if __name__=="__main__":
    start=perf_counter()
    precheck()
    expected=json.loads((OUT/"necessity.json").read_text())["cells"]
    results={name:replay_group(*name.split("-"),g) for name,g in expected.items()}
    elapsed=perf_counter()-start
    save("rare_replay.json",dict(cells=results,seconds=elapsed))
    print("seconds",elapsed)
