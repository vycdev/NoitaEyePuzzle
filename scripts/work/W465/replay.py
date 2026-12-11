"""Physical reconstruction and equality-only replay. Run with python3 -B."""
import csv
import json
from itertools import combinations
from screen import DATA, OUT, menus

NAMES = ("E1", "E2", "E4", "E5")


def physical():
    messages = json.loads((DATA/"messages.json").read_text())["messages"]
    with (DATA/"trigrams.csv").open() as f:
        csv_rows = {(r["message"], int(r["index"])):r for r in csv.DictReader(f)}
    bodies = {}
    for name in NAMES:
        key = "east"+name[1]
        m = messages[key]
        digits = {}
        # Route each physical cell to a triangle by its column residue.
        for r, line in enumerate(m["rows"]):
            for c, v in enumerate(line):
                side, place = (((0,0),(0,1),(1,2)), ((0,2),(1,1),(1,0)))[r%2][c%3]
                bucket = (r//2, 2*(c//3)+side)
                digits.setdefault(bucket, {})[place] = str(v)
        seq = []
        for i, (row, tri) in enumerate(sorted(digits)):
            s = "".join(digits[row, tri][j] for j in range(3))
            val = int(s, 5)
            rec = csv_rows[key,i]
            assert rec["digits_base5"] == s and int(rec["value"]) == val
            assert int(rec["row_pair"]) == row and rec["type"] == ("up","down")[tri%2]
            seq.append(val)
        assert seq == m["values"] and seq[1] == 66
        bodies[name] = seq[1:]
    return bodies


def edges(seq):
    return {(i,j) for j in range(len(seq)) for i in range(j) if seq[i] == seq[j]}


def witness(seq, labels):
    e = edges(seq)
    diff = edges(labels) ^ e
    if not diff:
        return None
    i,j = min(diff, key=lambda x:(x[1],x not in e,x[0]))
    if (i,j) in e:
        return ["split",i,j,labels[i],labels[j]]
    return ["merge",i,j,labels[i]]


def capacity(cols):
    n = min(map(len, cols))
    def transfer(k):
        return next((i for i in range(n) if cols[k][i]!=cols[k+1][i]), n)
    unions = [edges(c[:n]) for c in cols]
    diff = set.union(*unions) - set.intersection(*unions)
    i,j = min(diff, key=lambda x:x[::-1])
    pattern = [[c[i], c[j]] for c in cols]
    lim = min(j, transfer(0), transfer(2))
    # Token at i can be identified with the E1 label at i.
    tokens = cols[0][:lim]
    for k in (0,2):
        f = dict(zip(tokens, cols[k]))
        assert len(set(f.values())) == len(f)
        assert [f[t] for t in tokens] == cols[k][:lim] == cols[k+1][:lim]
    return dict(transfer=[transfer(0),transfer(2)], pattern_length=j,
                conflict=[i,j], labels=pattern, joint=lim)


def main():
    bodies = physical()
    print({k:len(v) for k,v in bodies.items()})
    cap = [capacity([bodies[k][a:] for k in NAMES]) for a in range(2)]
    print(cap)
    d = json.loads((OUT/"screen.json").read_text())
    quotes = ["YOU HAVE ANGERED THE GODS","KNOWLEDGE THROUGH PAIN","WISDOM THROUGH SACRIFICE"]
    for index, qs in enumerate([quotes]+list(menus())):
        high = 0
        for r in d["rows"]:
            text = qs[r["q"]-1]
            if not r["spaces"]:
                text = "".join(text.split())
            s = ["!"+text[0]] + [text[i-1:i+1] for i in range(1,len(text))] if r["digraph"] else text
            n = len(s)
            cols = [bodies[k][r["start"]:r["start"]+n] for k in NAMES]
            if not index:
                assert n == r["n"] and len(set(s)) == r["distinct"]
                for k,c in zip(NAMES,cols):
                    assert witness(s,c) == r[k], (r,k,witness(s,c))
            if cols[0]==cols[1] and cols[2]==cols[3] and edges(s)==edges(cols[0])==edges(cols[2]):
                high = max(high,2*n)
        assert high == (d["null"][index-1] if index else d["summary"]["observed"])
    (OUT/"capacity.json").write_text(json.dumps(cap,indent=2)+"\n")


if __name__ == "__main__":
    main()
