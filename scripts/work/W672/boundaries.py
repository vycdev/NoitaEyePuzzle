"""J: one PRNG, serial panel-key expansion, no reseed."""
from collections import Counter
from itertools import product
from time import perf_counter

from literal import PM, I, EN, FI, W, HEAD, inv, data, GEN, digest, save, ranks, PANELS
from replay import draws,shuffle
from reserved import initial

MACHINES = ("static","gak","clock","pos")
MATERIALS = ("identity","partial","final")
PAD = bytes(range(83,256))
UNIT = bytes(I)


def material(n,mode,early,lengths):
    rng = PM(initial(n)[1])
    other = draws(234899046,n)
    def step(src):
        q = rng.shuffle(src)
        physical = shuffle(other,src)
        assert q == physical
        return physical
    for m,length in enumerate(lengths):
        edge = step(I) if m or early else I
        rows = []
        if mode=="pos":
            for j in I:
                rows.append([j]+step(I[:j]+I[j+1:]))
        if mode in ("gak","clock"):
            for _ in range(1 if mode=="gak" else length):
                rows.append([0]+step(I[1:]))
        yield (edge,bytes(inv(edge))+PAD,rows,[bytes(inv(q))+PAD for q in rows])


def transposition(r):
    return bytes.maketrans(bytes([0,r]),bytes([r,0]))


SWAPS = [transposition(r) for r in I]


def path(schedules,mode,material_type,early,d,rows,plant=False):
    pos0 = bytes(inv(d))
    p = pos0
    book = list(d)
    packet = []
    for m,(wire,(edge,edge_inv,qs,maps)) in enumerate(zip(rows,schedules)):
        if m==0 and not early:
            p,book = pos0,list(d)
        elif material_type=="identity":
            p,book = UNIT,I[:]
        elif material_type=="partial":
            p,book = pos0,list(d)
        p = p.translate(edge_inv)
        book = [book[i] for i in edge]
        result = []
        for j,c in enumerate(wire):
            label = book[c] if plant else c
            x = p[label]
            if plant:
                assert x==c
            # Emit in the forward model from the independently advanced deck.
            assert book[x] == label
            result.append(x)
            if mode != "static":
                r = x if mode=="pos" else j if mode=="clock" else 0
                if mode!="pos":
                    p = p.translate(SWAPS[x])
                    book[0],book[x] = book[x],book[0]
                p = p.translate(maps[r])
                book = [book[a] for a in qs[r]]
                assert book[0]==label
        assert bytes(book).translate(p+PAD) == UNIT
        packet.append(bytes(result))
    assert len(packet) == 9
    return packet


def main():
    before = perf_counter()
    plants = 0
    text = [ranks(x,HEAD) for x in (EN,FI,EN,FI,EN,FI,EN,FI,EN)]
    for mode,early in product(MACHINES,(False,True)):
        mat = list(material(82,mode,early,list(map(len,text))))
        for src in MATERIALS:
            packet = path(mat,mode,src,early,initial(82)[0],text,True)
            assert packet == list(map(bytes,text))
            plants += 1
    print(plants,"plants",flush=True)
    wires = data()
    hist = {name:Counter() for name in MACHINES}
    outputs = []
    eligible = 0
    count = 0
    total = 0
    unique = set()
    closest = {}
    file = GEN/"boundary.tsv"
    GEN.mkdir(exist_ok=True,parents=True)
    with file.open("w") as f:
        print("n","mode","early","start","material",*PANELS,sep="\t",file=f)
        for n,mode,early in product(range(9,83),MACHINES,(False,True)):
            d,_ = initial(n)
            mat = None
            for start in (1,2,16):
                rows = [r[start:] for r in wires]
                if mat is None or mode=="clock":
                    mat = list(material(n,mode,early,list(map(len,rows))))
                for src in MATERIALS:
                    setting = n,mode,early,start,src
                    packet = path(mat,mode,src,early,d,rows)
                    bodies = [r[16-start:] for r in packet]
                    unique.add(b"".join(bodies))
                    total += sum(map(len,packet))
                    sizes = []
                    for panel,body in zip(PANELS,bodies):
                        k = len(set(body))
                        hist[mode][k] += 1
                        sizes.append(k)
                        if k < closest.get(mode,[84])[0]:
                            closest[mode] = [k,setting,panel]
                        if k <= 37:
                            eligible += 1
                            for shift in (0,1):
                                if all((v-shift)%83 < 37 for v in body):
                                    literal = "".join(W[(v-shift)%83] for v in body)
                                    assert bytes((v+shift)%83 for v in ranks(literal,W)) == body
                                    outputs.append((setting,panel,shift,literal))
                                    print(outputs[-1])
                    print(*setting,*sizes,sep="\t",file=f)
                    count += 1
            if n%10 == 0 and mode=="pos" and early:
                print(n,round(perf_counter()-before,3),flush=True)
    assert count == 74*4*2*3*3
    info = dict(settings=count,panels=9*count,distinct_packets=len(unique),
                histograms=hist,closest=closest,at_most_37=eligible,processed=total,
                plants=plants,outputs=outputs,file=digest(file),seconds=round(perf_counter()-before,5))
    save("boundary.json",info)
    print(count,len(unique),total,eligible,len(outputs),closest,info["seconds"])


if __name__=="__main__":
    main()
