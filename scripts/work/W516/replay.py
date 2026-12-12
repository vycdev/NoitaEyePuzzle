"""Independent data reconstruction and equality matrix replay. No producer imports."""
import csv, hashlib, json, random, time
from collections import Counter
from pathlib import Path
from itertools import combinations, product

OUT = Path("results/work/W516")
WORDS = ["NALJASILMÄHÄNNATOHONVAIHOITLIINAVUOTEHESI",
         "VEIKONNAINENNALJASILMÄKANTOIKAALIAKOASTA",
         "VEIKONNAINENNALJASILMÄTOIPONVETTÄVIERAHALLE"]
NAMES = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()

def rebuild():
    data = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    cells = {}
    with open("data/derived/trigrams.csv") as f:
        for row in csv.DictReader(f):
            k = row["message"]
            j = int(row["index"])
            r = 2*int(row["row_pair"])
            seq = cells.setdefault(k,[])
            assert j==len(seq)
            rec = data[k]["trigrams"][j]
            c = sum(t["row_pair"]==r//2 for t in data[k]["trigrams"][:j])
            left = c//2*3
            if c%2:
                coords = [[r+1,left+2],[r+1,left+1],[r,left+2]]
            else:
                coords = [[r,left],[r,left+1],[r+1,left]]
            assert rec["coordinates"]==coords
            s = "".join(str(data[k]["rows"][a][b]) for a,b in coords)
            assert s==row["digits_base5"] and int(s,5)==int(row["value"])==data[k]["values"][j]
            seq.append(int(s,5))
    order = sorted(set(x for seq in cells.values() for x in seq[1:]))
    assert len(order)==83
    return {k:[order.index(t) for t in cells[("east" if k[0]=="E" else "west")+k[1]][1:]]
            for k in NAMES}

def matrix(z):
    # Bit j in row i iff z_i = z_j.
    rows = {}
    for j,x in enumerate(z):
        rows[x] = rows.get(x,0) | 1<<j
    return tuple(rows[x] for x in z)

def code(s):
    return [(x,s[:i].count(x)%2) for i,x in enumerate(s)]

def arrangements(A,B):
    for h in (1,2):
        for r in A:
            for flip in range(2):
                k,l = r["bodies"][flip],r["bodies"][1-flip]
                (i,end),(j,stop) = r["coordinates"][flip],r["coordinates"][1-flip]
                for x,y in zip(range(i,end),range(j,stop)):
                    if x+41<=len(B[k]) and y>=12 and y-12+len(WORDS[h])<=len(B[l]):
                        yield (h,k,x,l,y-12,r["id"],flip,x-i,x+9<=end)

def pattern(X,h):
    z = code(X[0])+code(X[h])
    fixed = list(range(9))+list(range(53,62))
    n = sum(any(z[i]==z[j] for j in fixed) for i in range(len(z)) if i not in fixed)
    return matrix([z[i] for i in fixed]),matrix(z),n

def replay(B,M,X):
    pats = {h:pattern(X,h) for h in [1,2]}
    ok = []
    stems = 0
    for p in M:
        h,k,x,l,v = p[:5]
        small,full,n = pats[h]
        # Check one matrix entry before materializing the rest.
        if (B[k][x]==B[l][v+12])!=bool(small[0]&512):
            continue
        if matrix(B[k][x:x+9]+B[l][v+12:v+21])!=small:
            continue
        stems += 1
        if matrix(B[k][x:x+41]+B[l][v:v+len(X[h])])==full and n>=5:
            ok.append((p,n))
    return [len(ok),max((n for p,n in ok),default=0)],stems,ok

def packet(arm,i,B):
    r = random.Random(int(hashlib.sha256(("W516|%s|%d"%(arm,i)).encode()).hexdigest(),16))
    if arm=="T":
        X = []
        for s in WORDS:
            j = s.index("NALJASILM")
            a = list(s.replace("NALJASILM",""))
            r.shuffle(a)
            a[j:j] = "NALJASILM"
            X.append("".join(a))
        return B,X
    D = {}
    for k,b in B.items():
        if arm=="N":
            y = b[1:]
            while True:
                r.shuffle(y)
                if all(t!=u for t,u in zip([b[0]]+y,y)):
                    D[k] = [b[0]]+y
                    break
            assert Counter(D[k])==Counter(b)
        else:
            deck = [t for t in range(83) if t!=b[0]]
            r.shuffle(deck)
            deck.insert(b[0],b[0])
            D[k] = [deck[t] for t in b]
            assert matrix(D[k])==matrix(b)
    return D,WORDS

def diagnose(M,B,A):
    rows = {r["id"]:r["core_signature"] for r in A}
    out = {}
    with (OUT/"contradictions.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow("variant pair flip offset panel1 clock1 rank1 panel2 clock2 rank2 equality_required".split())
        for h in (1,2):
            s,t = code(WORDS[0]),code(WORDS[h])
            q = s[:9]+t[12:21]
            need = [i for i in range(9) if q[i]==q[i+9]]
            assert len(need)==7
            stats = Counter()
            for a,k,x,l,v,p,flip,d,inside in M:
                if a!=h:
                    continue
                y = v+12
                u,z = B[k][x:x+len(s)],B[l][v:v+len(t)]
                sig = rows[p]
                n = min(len(sig)-d,len(s),len(t)-12)
                stats["iso_possible"] += matrix(s[:n])==matrix(t[12:12+n])
                stats["sig1"] += matrix(s[:min(len(s),len(sig)-d)])==matrix(sig[d:d+len(s)])
                left = max(0,12-d)
                stats["sig2"] += matrix(t[left:left+len(sig)-max(0,d-12)])==matrix(sig[max(0,d-12):max(0,d-12)+len(t)-left])
                stats["panel1"] += matrix(s)==matrix(u)
                stats["panel2"] += matrix(t)==matrix(z)
                stats["stem_both_local"] += matrix(u[:9])==matrix(z[12:21])==matrix(s[:9])
                stats["direct_"+str(sum(u[i]==z[12+i] for i in need))] += 1
                # A cross-leg failure on the same tag suffices.
                i = next(i for i in need if u[i]!=z[12+i])
                w.writerow([h,p,flip,d,k,x+i,u[i],l,y+i,z[12+i],1])
            out[h] = stats
    return out

def main():
    start = time.monotonic()
    report = json.loads((OUT/"screen.json").read_text())
    assert WORDS==report["texts"]
    A = json.loads(Path("results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())["rows"]
    B = rebuild()
    M = list(arrangements(A,B))
    assert replay(B,M,WORDS)==(report["score"],report["stem_only"],report["hits"])
    for key,counts in report["by_row"].items():
        assert counts==[sum(p[0]==h and p[5]==key and p[6]==flip for p in M)
                        for h,flip in product((1,2),(0,1))]
    for row,pos,neg,wrong in report["plants"]:
        h,k,x,l,v = row[:5]
        assert tuple(row) in M
        C = {q:[81,82]*(len(b)//2)+[81]*(len(b)%2) for q,b in B.items()}
        tokens = code(WORDS[0])+code(WORDS[h])
        ranks = [tokens.index(t) for t in tokens]
        assert max(ranks)<80
        C[k][x:x+41],C[l][v:v+len(WORDS[h])] = ranks[:41],ranks[41:]
        score,_,ok = replay(C,M,WORDS)
        assert score==pos and tuple(row)==ok[0][0]
        C[k][wrong] = 80
        assert replay(C,M,WORDS)[0]==neg
    out = {"diagnosis":diagnose(M,B,A)}
    for arm in "NTR":
        hist,counts = Counter(),Counter()
        for i in range(999):
            D,X = packet(arm,i,B)
            score,stems,_ = replay(D,M,X)
            hist[str(tuple(score))]+=1
            counts[str(stems)]+=1
        if arm!="R":
            assert hist==report[arm]["hist"] and counts==report[arm]["stem_hist"]
        out[arm] = {"hist":hist,"stems":counts}
    out["seconds"] = time.monotonic()-start
    print(out)
    (OUT/"replay.json").write_text(json.dumps(out,indent=2)+"\n")

if __name__=="__main__":
    main()
