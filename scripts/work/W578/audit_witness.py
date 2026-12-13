"""Verify every submitted word-order witness without using the search."""
import itertools
import time
import sys
from audit_rank import model, ref, OUT, json


def main():
    t = time.monotonic()
    report = {}
    label = "extra" if "--extra" in sys.argv else "witness"
    primary = json.loads((OUT/(label+".json")).read_text())
    for lang,size in (("EN",26),("FI",29)):
        book = ref.parse(lang)
        total = model(book,size)
        direct = ref.Model(book,size)
        raw = json.loads((OUT/(lang+".json")).read_text())["test"]
        rows = json.loads((OUT/(lang+"_witness.json")).read_text())
        if label=="extra":
            additions = json.loads((OUT/(lang+"_extra.json")).read_text())
            assert all(rows[int(i)] is None for i in additions)
            rows = [additions.get(str(i)) for i in range(len(rows))]
        assert len(rows)==len(raw)==512
        err = 0
        wins = count = changed = movable = 0
        for row,(r,x,n,*_) in zip(rows,raw):
            if row is None:
                continue
            count += 1
            perms,units,join,full = row
            s,ids = book[r]
            orig,new = [],[]
            assert len(perms)==9
            for p,k,length in zip(perms,x,ref.LENS):
                tokens = ["".join(s[i] for i in v) for u,v in
                          itertools.groupby(range(k,k+length),key=ids.__getitem__)]
                left = tokens.pop(0) if k and ids[k]==ids[k-1] else ""
                right = tokens.pop() if k+length<len(s) and ids[k+length-1]==ids[k+length] else ""
                assert sorted(p)==list(range(len(tokens)))
                z = [tokens[i] for i in p]
                old = {(tokens[i-1],tokens[i]) for i in range(1,len(tokens))}
                assert old.isdisjoint((z[i-1],z[i]) for i in range(1,len(z)))
                displacement = sum(tokens[j]!=tokens[i] for i,j in enumerate(p))
                assert displacement*5>=4*len(p)
                changed += displacement
                movable += len(p)
                orig.append(s[k:k+length])
                new.append(left+"".join(z)+right)
            delta = sum(map(total,new))-sum(map(total,orig))
            assert delta==units
            diff = direct.score(new)-direct.score(orig)
            err = max(err,abs(full-diff),abs(join-diff*1000/n))
            assert (diff>0)==(join>0)==(full>0)
            wins += diff>0 and delta>0
        assert err<1e-10
        assert (count,wins)==(primary[lang]["complete"],primary[lang]["wins"])
        report[lang] = dict(verified=count,wins=wins,max_error=err,changed=changed,movable=movable)
        print(lang,report[lang])
    report["seconds"] = time.monotonic()-t
    (OUT/("audit_"+label+".json")).write_text(json.dumps(report)+"\n")


if __name__=="__main__":
    main()
