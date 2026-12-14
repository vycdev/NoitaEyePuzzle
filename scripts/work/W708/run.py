"""Orchestrate the W708 exact decision screen. Run from repository root with -B."""
import ast
import csv
import json
import re
import subprocess
import sys
import time
from collections import Counter
from itertools import combinations, product
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[3]
assert ROOT == Path.cwd()
WORK = Path("generated/work_W708")
OUT = Path("results/work/W708")
sys.path.insert(0, "scripts/work/W690")
import w690lib as L
sys.path.pop(0)


def pure(path, names, **ns):
    """Reuse only named pure functions. The old drivers perform file I/O at module level."""
    tree = ast.parse(Path(path).read_text())
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name in names]
    exec(compile(tree, path, "exec"), ns)
    return [ns[k] for k in names]


land2, = pure("scripts/work/W690/verify.py", ["land2"], L=L)
dr_encrypt, = pure("scripts/dr2012_model.py", ["physical", "encrypt"],
                   N=83, IDENTITY=list(range(83)), SPACE=26)[1:]


def run(exe, mode, text=""):
    return subprocess.run([str(WORK / exe), mode], input=text, text=True,
                          stdout=subprocess.PIPE, check=True).stdout


def write(name, result):
    (OUT / (name + ".json")).write_text(json.dumps(result, indent=1) + "\n")


def decks():
    p, g, seed = 2147483647, 16807, 234899046
    ref = json.loads(Path("results/work/W671/deck.json").read_text())
    assert [ref[x] for x in ("p", "multiplier", "initial_state")] == [p, g, seed]
    states = [seed * pow(g, k, p) % p for k in range(1, 83)]
    idx = [(2*i*s+p)//(2*p) for i, s in zip(range(82, 0, -1), states)]
    alt = [(i+1)*s//p for i, s in zip(range(82, 0, -1), states)]
    assert states == ref["raw_draws"] and idx == ref["j"] and alt == ref["random_inclusive_j"]
    diff = [k+1 for k in range(82) if idx[k] != alt[k]]
    assert diff == ref["differing_draw_numbers"]
    tables = L.key_material()
    def shuffle(js):
        deck = list(range(83))
        for i,j in zip(range(82,0,-1), js):
            deck[i],deck[j] = deck[j],deck[i]
        return deck
    assert shuffle(alt)[74:] == ref["inclusive_tail"]
    assert shuffle(idx) == ref["deck"] and ref["match"]
    assert states[-1] == 278659395 == ref["state_after_shuffle"] and states[8] == 1465118639
    assert states[-1]*g%p == 1914101305
    for name,k in (("D9",9),("D",82)):
        deck = shuffle(idx[:k])
        assert tables[name]["X"] == deck and tables[name]["state_after_X"] == states[k-1]
        assert deck[74:] == ref["c0_by_id"] == L.DEAL
    return {k:v["X"] for k,v in tables.items()}


def wires():
    path = "data/derived/trigrams.csv"
    values = L.load_messages("data/derived/messages.json", path)
    rows = {name:[] for name in L.ORDER}
    with open(path) as f:
        for r in csv.DictReader(f):
            v = int(r["digits_base5"], 5)
            row = rows[r["message"]]
            assert len(row) == int(r["index"]) and v == int(r["value"])
            row.append(v)
    assert list(rows.values()) == values
    return values


def line(v):
    return " ".join(map(str,v))+"\n"


def packet(deck, rows):
    return line([len(deck),len(rows)])+line(deck)+"".join(line([len(r)]+r) for r in rows)


def input_text(policies=(0,1)):
    tables, values = decks(), wires()
    return "".join(line([key,f,opt])+packet(deck,[r[f:] for r in values])
                   for opt in policies for key,deck in tables.items() for f in (1,3))


def physical(deck, kind, i, j):
    y = deck.copy()
    if kind == "swap":
        y[i],y[j] = y[j],y[i]
    elif kind == "rev":
        y[i:j+1] = reversed(y[i:j+1])
    elif kind == "ins":
        y.insert(j,y.pop(i))
    else:
        assert kind == "id"
    return y


def check_menu():
    raw = Counter()
    I = list(range(83))
    for i in I:
        for j in I:
            if i<j: raw[tuple(physical(I,"swap",i,j))] += 1
            if i<=j: raw[tuple(physical(I,"rev",i,j))] += 1
            if i!=j: raw[tuple(physical(I,"ins",i,j))] += 1
    stats = Counter()
    for rec in run("scan","menu").splitlines():
        kind,i,j,m,*v = rec.split()
        pull = physical(I,kind,int(i),int(j))
        assert L.inverse(pull) == list(map(int,v))
        assert raw.pop(tuple(pull)) == int(m)
        stats[kind+","+m] += 1
    assert not raw
    return stats


def draw_op(rng,n,kind):
    i,j = rng.sample(range(n),2)
    if kind!="ins" and i>j: i,j=j,i
    return kind,i,j


def step(deck,d,op,apply):
    z = deck[d:]+deck[:d]
    return physical(z,*op) if apply else z


def forward(deck,d,h,op,readers,bits):
    ys = []
    for row,use in zip(readers,bits,strict=True):
        z = deck[:]
        y = []
        for v,b in zip(row,use,strict=True):
            assert not b or v==h
            y.append(z[v])
            z = step(z,d,op,b)
        ys.append(y)
    return ys


def brute(deck,d,h,op,opt,rows,sizes,stats,width=False):
    # Enumerate physical switch strings including final switches. A non-h
    # read has exactly one continuation. No bank or safety pruning in this DFS.
    footprints = []
    def visit(k,t,z,seen):
        if t==len(rows[k]):
            if k+1==len(rows):
                footprints.append(seen)
            else:
                visit(k+1,0,deck,seen)
            return
        v = z.index(rows[k][t])
        for b in ([False,True] if opt and v==h else [v==h]):
            visit(k,t+1,step(z,d,op,b),seen|{v})
    visit(0,0,deck,{h})
    stats["histories"] += len(footprints)
    if width:
        mx=min(map(len,footprints))
        return sum(1<<i for i,a in enumerate(sizes) if mx<=a)
    out = 0
    for i,a in enumerate(sizes):
        for sites in combinations(range(len(deck)),a):
            stats["all_subsets"] += 1
            if h not in sites: continue
            stats["banks_with_h"] += 1
            # Explicitly emit every ordered pair from a reset, including self pairs.
            if any(deck[x]==step(deck,d,op,b)[y] for x,y in product(sites,repeat=2)
                   for b in ([True,False] if opt and x==h else [x==h])): continue
            hits = [f.issubset(sites) for f in footprints]
            stats["legal_bank_history_pairs"] += len(hits)
            if any(hits): out |= 1<<i
    return out


def prose(alpha):
    name = "english_pg5186" if len(alpha)==27 else "finnish_pg7000"
    raw = Path("data/reference_texts/kalevala_"+name+".txt").read_text().upper()
    return re.sub("[^"+alpha[:-1]+"]+", " ", raw)


def controls(width=False):
    t0=time.monotonic()
    rng = Random(708)
    tables = decks()
    result = dict(menu=check_menu(), states=[1465118639,278659395], seed=708)
    feed, tests = [], []
    def add(tag,deck,d,h,op,opt,ys,sizes,mask,readers=None,bits=None):
        inv = L.inverse(physical(list(range(len(deck))),*op))
        buf = line([d,h,int(opt),int(readers is not None),*sizes])+packet(deck,ys)+line(inv)
        if readers is not None:
            buf += "".join(line([v,int(b)]) for row,use in zip(readers,bits)
                           for v,b in zip(row,use))
        feed.append(buf)
        tests.append((tag,mask))
    stats = Counter()
    for trial in range(2400):
        n = rng.choice([5,7,11])
        deck = rng.sample(range(n),n)
        d,h = rng.randrange(1,n),rng.randrange(n)
        op = draw_op(rng,n,rng.choice(["swap","rev","ins","id"]))
        sizes = sorted(rng.sample(range(1,n//2+2),3))
        # Mix short random packets with high-trigger paths. Both policies
        # are decided on the identical wires including resets and repeats.
        rows = [[rng.choice([h,h,rng.randrange(n)]) for _ in range(rng.randint(1,5))]
                for _ in range(rng.randint(1,3))]
        bits = [[v==h and rng.choice([False,True]) for v in row] for row in rows]
        ys = forward(deck,d,h,op,rows,bits)
        masks = []
        for opt in (False,True):
            mask = brute(deck,d,h,op,opt,ys,sizes,stats,width)
            masks.append(mask)
            add("tiny_"+str(int(opt)),deck,d,h,op,opt,ys,sizes,mask)
        stats["mandatory_only"] += (masks[0]&~masks[1]).bit_count()
        stats["optional_only"] += (masks[1]&~masks[0]).bit_count()
    result["brute"] = stats
    ncells=0
    for trial in range(2000):
        deck = rng.sample(range(83),83)
        d = rng.choice([1,82]) if trial<500 else rng.randrange(1,83)
        h = rng.randrange(83)
        op = draw_op(rng,83,rng.choice(["swap","rev","ins"]))
        opt = trial%2
        readers = [[h if rng.random()<.30 else rng.randrange(83) for _ in range(rng.randint(6,140))]
                   for _ in range(2)]
        bits = [[v==h and (not opt or rng.randrange(2)) for v in row] for row in readers]
        ys = forward(deck,d,h,op,readers,bits)
        ncells+=sum(map(len,readers))
        if trial<500:
            pull=physical(list(range(83)),*op)
            assert land2(deck,d==1,h,None,pull,None,"gather",h)==step(deck,d,op,True).index(deck[h])
            if not opt:
                assert L.physical_run(deck,d==1,h,L.NONE,pull,None,"gather",bodies=ys)==readers
        add("positions",deck,d,h,op,opt,ys,[27,30,37],None,readers,bits)
    result["random_trace_cells"]=ncells
    result["W690_marked"]=500
    result["W690_physical_packets"]=250
    for lang,alpha in [("EN",L.EN),("FI",L.FI)]:
        src=prose(alpha)
        A=len(alpha)
        for key,deck in tables.items():
            for f,opt,kind in product([1,3],[False,True],["swap","rev","ins"]):
                for _ in range(2):
                    d,h=rng.randrange(1,83),rng.randrange(83)
                    # Separated sites in step order, no h-1.
                    sites = [(h+i*d)%83 for i in rng.sample(range(2,82,2),A-1)]+[h]
                    while True:
                        op=draw_op(rng,83,kind)
                        dest=step(deck,d,op,True).index(deck[h])
                        if dest not in sites: break
                    readers=[]
                    for length in L.LENGTHS:
                        i=rng.randrange(len(src)//8,7*len(src)//8)
                        readers.append([sites[alpha.index(c)] for c in src[i:i+length-f]])
                    bits=[[v==h and (not opt or rng.randrange(2)) for v in row] for row in readers]
                    if opt: assert {b for row,use in zip(readers,bits) for v,b in zip(row,use) if v==h}=={0,1}
                    ys=forward(deck,d,h,op,readers,bits)
                    assert all(a!=b for row in ys for a,b in zip(row,row[1:]))
                    if not opt and lang=="EN":
                        inv=pow(d,-1,83)
                        pull=physical(list(range(83)),*op)
                        params=dict(physical=deck,advance=d,sites=[v*inv%83 for v in sites],
                                    row=[pull[v*d%83]*inv%83 for v in range(83)])
                        assert dr_encrypt(params,[[sites.index(v) for v in row] for row in readers])==ys
                        result["dr2012"]=result.get("dr2012",0)+1
                    tag="_".join([lang,key,str(f),str(int(opt)),kind])
                    add(tag,deck,d,h,op,opt,ys,[A]*3,7,readers,bits)
                    # A second move sends h back to h, unsafe even without adjacent spaces.
                    bad=("swap",(h-d)%83,h)
                    assert forward(deck,d,h,bad,[[h,h]],[[1,1]])==[[deck[h]]*2]
                    bad_y=forward(deck,d,h,bad,readers,bits)
                    assert all(a!=b for row in bad_y for a,b in zip(row,row[1:]))
                    add("unsafe",deck,d,h,bad,opt,bad_y,[A]*3,7 if width else 0,readers,bits)
    # Force h-1 via a second reset, rescue it by the mandatory move. This
    # packet is illegal under optional use even if the skip branch isn't taken.
    for d in range(1,83):
        deck=tables["D"]
        h=rng.randrange(83)
        x=(h-d)%83
        op=("swap",x,(x-d)%83)
        for opt in (False,True):
            add("skip_unsafe_"+str(int(opt)),deck,d,h,op,opt,[[deck[h]],[deck[x]]],
                [27,30,37],0 if opt and not width else 7)
    out=run("scan","wcontrols" if width else "controls","".join(feed)).splitlines()
    counts=Counter()
    failtypes=Counter()
    splits=Counter()
    for i,((tag,mask),rec) in enumerate(zip(tests,out,strict=True)):
        got,b,*why = rec.split()
        if mask is not None:
            assert mask==int(got) and "unknown" not in why,(i,tag,mask,rec)
        counts[tag]+=1
        failtypes.update(why)
        splits[tag]+=int(b)
    result.update(packets=counts,decisions=splits,by_size=failtypes,seconds=time.monotonic()-t0)
    print(result["brute"],sum(counts.values()),result["seconds"])
    write("width_controls" if width else "controls",result)


def scan(width=False):
    reasons="prePair preWidth preExtend landing landingExtend pair width extend yes unknown".split()
    runs={}
    for rec in run("scan","width" if width else "scan",input_text((1,) if width else (0,1))).splitlines():
        typ,deck,f,opt,*vals=rec.split()
        row=runs.setdefault(deck+f+opt,dict(deck=deck,start=int(f),optional=int(opt),prefix={},groups=[]))
        if typ=="pre":
            g,d,u=vals
            row["prefix"][g]=[int(d),int(u)]
        if typ=="end":
            row.update(seconds=float(vals[0]),decisions=int(vals[1]))
        if typ!="run": continue
        g,op,*tail=vals
        v=iter(map(int,tail))
        cell=dict(first=g,move=op,n=next(v),raw=next(v),forks=next(v))
        for A in [27,30,37]:
            counts={k:[next(v),next(v)] for k in reasons}
            depth={next(v):next(v) for _ in range(next(v))}
            assert sum(x for x,y in counts.values())==cell["n"]==sum(depth.values())+counts["yes"][0]+counts["unknown"][0]
            assert sum(y for x,y in counts.values())==cell["raw"]
            cell[str(A)]=dict(counts={k:w for k,w in counts.items() if w[0]},depth=depth)
        assert not list(v)
        row["groups"].append(cell)
    assert len(runs)==(4 if width else 8)
    for row in runs.values():
        assert sum(c["n"] for c in row["groups"])==90424516
        assert sum(c["raw"] for c in row["groups"])==93208170
        assert sum(c["forks"] for c in row["groups"])==row["decisions"]<=20000000
        assert sum(x for x,y in row["prefix"].values())==6806
        print(row["deck"],row["start"],row["optional"],row["prefix"],
              [sum(c[str(A)]["counts"].get("yes",[0])[0] for c in row["groups"]) for A in [27,30,37]])
    write("width" if width else "scan",list(runs.values()))


if __name__=="__main__":
    {"controls":controls,"scan":scan,"wcontrols":lambda:controls(True),"width":lambda:scan(True)}[sys.argv[1]]()
