"""W516. Compare equality patterns only. Run from repository root with python3 -B."""
import csv, hashlib, json, random, sys, time, unicodedata
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import corpus

OUT = Path("results/work/W516")
ATLAS = Path("results/eye_passage_context_atlas_20261029/ATLAS.json")
K = Path("data/reference_texts/kalevala_finnish_pg7000.txt")
E = Path("data/derived")
LABELS = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
LENGTHS = [98,102,117,101,136,123,118,119,113]
STEM = "NALJASILM"
START = (0,12,12)

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f"W516|{arm}|{i}".encode()).digest(),"big"))

def verse():
    lines = unicodedata.normalize("NFC",K.read_text()).upper().splitlines()
    assert [lines[i-1].strip() for i in [9868,10396,11252]] == [
        x+" RUNO" for x in ["KAHDESKOLMATTA","KOLMASKOLMATTA","NELJÄSKOLMATTA"]]
    strip = lambda x: "".join(filter(str.isalpha,x))
    texts = []
    for lo,hi,needle,expected in [(9868,10396,"NALJASILMÄHÄNNATOHON",[10152]),
                                (10396,11252,"VEIKONNAINENNALJASILMÄ",[11206,11214])]:
        hits = [i for i in range(lo,hi) if needle in strip(lines[i-1])]
        assert hits == expected
        texts.extend(strip(lines[i-1]+lines[i]) for i in hits)
    assert tuple(s.index(STEM) for s in texts) == START
    return texts

def inputs():
    data = corpus.load()
    bodies = {}
    with open(E/"trigrams.csv") as f:
        rows = csv.reader(f)
        next(rows)
        for label,name,n in zip(LABELS,corpus.NAMES,LENGTHS):
            m = data[name]
            triangles = corpus.triangles(m["rows"])
            assert triangles == m["trigrams"]
            for t in triangles:
                assert next(rows) == [name,str(t["index"]),str(t["row_pair"]),t["type"],
                                      "".join(map(str,t["digits"])),str(t["value"])]
            assert m["values"] == [t["value"] for t in triangles]
            b = m["values"][1:]
            assert b[0] == 66 and len(b)==n and all(x!=y for x,y in zip(b,b[1:]))
            bodies[label] = b
        assert next(rows,None) is None
    chart = sorted(set().union(*bodies.values()))
    assert len(chart)==83
    atlas = json.loads(ATLAS.read_text())["rows"]
    assert len(atlas)==18
    for r in atlas:
        assert len(set(r["bodies"]))==2
        for label,(a,b) in zip(r["bodies"],r["coordinates"]):
            w = bodies[label][a:b]
            d = {}
            assert len(w)==b-a==r["length"]
            assert [d.setdefault(x,len(d)) for x in w]==r["core_signature"]
    return {k:[chart.index(v) for v in b] for k,b in bodies.items()},atlas

def placements(atlas,texts):
    for r in atlas:
        for alt in (1,2):
            for flip in (0,1):
                (a,(i,_)),(b,(j,_)) = list(zip(r["bodies"],r["coordinates"]))[::1-2*flip]
                for h in range(r["length"]):
                    u,v = i+h,j+h-12
                    if 0<=u<=LENGTHS[LABELS.index(a)]-len(texts[0]) and 0<=v<=LENGTHS[LABELS.index(b)]-len(texts[alt]):
                        yield (alt,a,u,b,v,r["id"],flip,h,h+len(STEM)<=r["length"])

def tags(s):
    bits = Counter()
    z = []
    for x in s:
        z.append(x+str(bits[x]))
        bits[x] ^= 1
    return z

def pattern(texts,alt):
    x,y = tags(texts[0]),tags(texts[alt])
    stem = x[:9]+y[12:21]
    other = x[9:]+y[:12]+y[21:]
    order = [i for i,t in enumerate(other) if t in stem]
    return (stem,other,order)

def inject(t,w):
    f,g = {},{}
    for a,b in zip(t,w):
        if f.setdefault(a,b)!=b or g.setdefault(b,a)!=a:
            return False
    return True

def rankwords(B,p,lens):
    alt,a,u,b,v = p[:5]
    x,y = B[a][u:u+lens[0]],B[b][v:v+lens[alt]]
    return x[:9]+y[12:21],x[9:]+y[:12]+y[21:]

def search(B,menu,texts,detail=False):
    pats = {i:pattern(texts,i) for i in (1,2)}
    lens = list(map(len,texts))
    hits,stems = [],0
    best = 0
    for p in menu:
        s,t,order = pats[p[0]]
        _,a,u,b,v = p[:5]
        if not inject(s,B[a][u:u+9]+B[b][v+12:v+21]):
            continue
        stems += 1
        w,z = rankwords(B,p,lens)
        if len(order)>=5 and inject(s+t,w+z):
            hits.append(p)
            best = max(best,len(order))
    score = (len(hits),best)
    return (score,hits,stems) if detail else score

def shuffled(B,i):
    R = rng("N",i)
    C = {}
    for k,b in B.items():
        w = b[1:]
        while True:
            R.shuffle(w)
            if w[0]!=b[0] and all(x!=y for x,y in zip(w,w[1:])):
                C[k] = b[:1]+w
                break
    return C

def permute(texts,i):
    R = rng("T",i)
    result = []
    for s,k in zip(texts,START):
        z = list(s[:k]+s[k+9:])
        R.shuffle(z)
        result.append("".join(z[:k])+STEM+"".join(z[k:]))
    return result

def plants(menu,texts):
    # Synthetic local displays, with blank space represented by alternating unused ranks.
    out = []
    for alt in (1,2):
        for flip in (0,1):
            subset = [p for p in menu if p[0]==alt and p[6]==flip]
            for p in (subset[0],subset[-1]):
                _,a,u,b,v = p[:5]
                C = {k:[81+i%2 for i in range(n)] for k,n in zip(LABELS,LENGTHS)}
                d = {}
                for k,j,l in [(a,u,0),(b,v,alt)]:
                    C[k][j:j+len(texts[l])] = [d.setdefault(t,len(d)) for t in tags(texts[l])]
                assert len(d)<80
                ok = search(C,menu,texts,True)
                assert p in ok[1]
                idx = pattern(texts,alt)[2][0]
                assert idx<len(texts[0])-9
                C[a][u+9+idx] = 80
                bad = search(C,menu,texts,True)
                assert p not in bad[1]
                out.append([p,ok[0],bad[0],u+9+idx])
    return out

def main():
    start = time.monotonic()
    texts = verse()
    B,A = inputs()
    menu = list(placements(A,texts))
    controls = plants(menu,texts)
    score,hits,stems = search(B,menu,texts,True)
    result = dict(texts=texts,plants=controls,score=score,hits=hits,stem_only=stems,
        pins={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
              [K,ATLAS,E/"messages.json",E/"trigrams.csv",Path("scripts/corpus.py")]},
        by_row={r["id"]:[sum(p[5:7]==(r["id"],f) and p[0]==i for p in menu)
                         for i in (1,2) for f in (0,1)] for r in A})
    for i in (1,2):
        sub = [p for p in menu if p[0]==i]
        s,t,order = pattern(texts,i)
        result[str(i)] = dict(total=len(sub),unique=len(set(p[:5] for p in sub)),
                        contained=sum(p[-1] for p in sub),bindings=len(set(s)),
                        aligned=sum(x==y for x,y in zip(s,s[9:])),predicted=len(order),
                        split=[sum(x in s for x in z) for z in [t[:32],t[32:44],t[44:]]])
    for name in ("N","T"):
        scores = []
        stemfreq = Counter()
        for i in range(999):
            C,X = (shuffled(B,i),texts) if name=="N" else (B,permute(texts,i))
            z,_,c = search(C,menu,X,True)
            scores.append(z)
            stemfreq[c]+=1
        result[name] = dict(hist=dict(Counter(map(str,scores))),stem_hist=dict(stemfreq),
                            p=(1+sum(x>=score for x in scores))/1000)
    result["seconds"] = time.monotonic()-start
    (OUT/"screen.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)
if __name__=="__main__":
    main()
