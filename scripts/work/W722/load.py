import json, csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))   # scripts/work/W722 -> repository root
def datafile(name, repo_rel):
    """Local copy in the script folder if present, else the repository file."""
    p = os.path.join(HERE, name)
    return p if os.path.exists(p) else os.path.join(ROOT, repo_rel)
ORDER = ["east1","west1","east2","west2","east3","west3","east4","west4","east5"]
NAMES = ["E1","W1","E2","W2","E3","W3","E4","W4","E5"]
P = 2147483647; S0 = 234899046
def messages():
    m = json.load(open(datafile("messages.json", "data/derived/messages.json")))["messages"]
    vals = [list(m[k]["values"]) for k in ORDER]
    # cross-check with base-5 digits
    rows = {}
    for r in csv.DictReader(open(datafile("trigrams.csv", "data/derived/trigrams.csv"))):
        d = r["digits_base5"]; v = int(d[0])*25+int(d[1])*5+int(d[2])
        assert v == int(r["value"])
        rows.setdefault(r["message"], []).append((int(r["index"]), v))
    for k, vv in zip(ORDER, vals):
        x = [v for _, v in sorted(rows[k])]
        assert x == vv, k
    assert [len(v) for v in vals] == [99,103,118,102,137,124,119,120,114]
    return vals
def deck(nswaps):
    s = S0; d = list(range(83))
    for i in range(82, 82-nswaps, -1):
        s = 16807*s % P
        j = (i*s + P//2)//P
        d[i], d[j] = d[j], d[i]
    return d, s
def decks():
    D, sD = deck(82); D9, s9 = deck(9)
    assert sD == 278659395 and s9 == 1465118639
    tail = [50,80,36,76,63,34,27,77,33]
    assert D[74:] == tail and D9[74:] == tail
    return {"D9": D9, "D": D}
if __name__ == "__main__":
    v = messages(); dk = decks()
    print([x[0] for x in v]); print(dk["D"][:20])
    w = json.load(open(datafile("w671_deck.json", "results/work/W671/deck.json")))
    assert w["deck"] == dk["D"]; print("D matches results/work/W671/deck.json")
