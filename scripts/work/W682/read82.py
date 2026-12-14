"""C. Complete CANON82 displays. Redirect to generated/work_W682/ if desired."""
import ast
from hashlib import sha256
from time import perf_counter
import json

from screen import ROOT, OUT, EN, FI, Tape, primary, save, PANELS, C0
import scalar
from paths import MAX_EVENT


def alphabet():
    path = ROOT / "scripts/tier1_game_seeded_keyword_autokey.py"
    tree = ast.parse(path.read_text())
    inventory, = (ast.literal_eval(node.value) for node in tree.body
                  if isinstance(node, ast.Assign) and len(node.targets)==1
                  and getattr(node.targets[0],"id","")=="INVENTORY82")
    result = "".join(sorted(inventory))
    assert len(result)==len(set(result))==82
    return result


def decode(alpha, stream, prev, body):
    i = 0
    letters = []
    for y in body:
        ranks = {prev}
        assert y != prev
        for _ in range(MAX_EVENT):
            value = stream[i]
            i += 1
            if value == y:
                letters.append(alpha[len(ranks)-1])
                break
            ranks.add(value)
        else:
            raise OverflowError("event")
        prev = y
    return "".join(letters)


def main():
    before = perf_counter()
    a = alphabet()
    rows = primary()
    compare = scalar.rows()
    assert rows == compare
    report = []
    for case in json.loads((OUT/"bounds.json").read_text())["cases"]:
        start, n, mode, mapped, rule = case["key"]
        if rule != "distinct":
            continue
        rng = Tape(n, mode, mapped)
        ref = scalar.Stream(n, mode, mapped)
        for text in (EN, FI):
            control = text+a+text
            before_first = C0[0] if start==1 else 5
            coded = scalar.encode(ref,before_first,list(map(a.index,control)),rule)[0]
            assert decode(a,rng,before_first,coded)==control
        packet = [decode(a,rng,row[start-1],row[start:]) for row in rows]
        for word, panel in zip(packet, case["panels"]):
            seen = sorted({1+a.index(ch) for ch in word})
            assert max(seen)==panel["min_width"] and seen==panel["support"]
        scalar.replay(compare,packet,start,n,mode,mapped,rule,a)
        display = "\n".join(f"{p} {word}" for p,word in zip(PANELS,packet))
        digest = sha256(display.encode()).hexdigest()
        report.append(dict(key=case["key"],chars=sum(map(len,packet)),sha256=digest))
        print(start,n,mode,"deck" if mapped else "raw")
        print(display)
    assert len(report)==24
    save("read82.json",dict(alpha=a, receipts=report, seconds=perf_counter()-before))


if __name__=="__main__":
    main()
