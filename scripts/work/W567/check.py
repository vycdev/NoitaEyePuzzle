"""Cross-check both supplied-key sensitivity runs and the reported tables."""
import json
from screen import OUT, MENU, KEYS, LENGTHS, replay, sources, legal
from census import membership, FULL, count
from letters import ALLOWED


def threshold_count(w, palette):
    # Cartesian-product method in verse.py is checked by intersecting bit sets
    # at slot positions calculated using unbounded counters instead of list rotation.
    union = 0
    for order,sign in MENU:
        turns = [0]*3
        mask = FULL
        for prev,x in zip([66]+w,w):
            i = prev % 3
            j = order[i]
            n = len(KEYS[j])
            mask &= membership(j,turns[i]%n,x,sign,palette)
            if not mask:
                break
            turns[i] += 1
            if turns[i]%n == 0:
                turns[(i+1)%3] += 1
        union |= mask
    return count(union)


def main():
    en,fi = sources()
    base,lower = [json.loads((OUT/f).read_text()) for f in ("verse.json","lower_verse.json")]
    assert len(base)==len(lower)==24
    joint = 0
    for tag,a in base.items():
        b = lower[tag]
        assert a["positions"]==b["positions"] and a["counts"]==b["counts"]
        lang,idx = tag.split("-")
        src = en if lang=="EN" else fi
        order,sign = MENU[int(idx)]
        keys = [KEYS[j] for j in order]
        end = 0
        for i,((r,t),n) in enumerate(zip(a["positions"],LENGTHS)):
            assert r==1 and end<=t
            end = t+n-1
            w,_ = replay(src[t:end],keys,sign)
            assert len(w)==n-1 and legal(w)
            if i==4:
                for record,palette in ((a,range(30)),(b,ALLOWED)):
                    assert threshold_count(w,palette)==record["exact_count"]
        p = sorted((rec[arm]+1)/200 for rec in (a,b) for arm in ("N1","keys"))
        joint += all(v <= .05/(4-i) for i,v in enumerate(p))
    print("Joint",joint)
    for records in (base,lower):
        print("Pass",sum(r["both"] for r in records.values()))
        for key in ("N1","keys","exact_count","exact_tail"):
            data = [r[key] for r in records.values()]
            print(key,min(data),max(data))
    for f in ("screen.json","letters.json"):
        rec = json.loads((OUT/f).read_text())
        d = max(map(max,rec["scores"]))
        for arm in ("N1","keys"):
            vals = rec[arm]["maxima"]
            assert len(vals)==199 and (1+sum(x>=d for x in vals))/200==rec[arm]["p"]
    files = list(OUT.glob("*.json"))
    assert max(f.stat().st_size for f in files)<2**20
    assert sum(f.stat().st_size for f in files)<5*2**20


if __name__=="__main__":
    main()
