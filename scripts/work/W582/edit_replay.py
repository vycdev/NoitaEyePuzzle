from audit import *
from verify import independent
from pattern import row
from edit import price
import subprocess


def direct(x,w,b,h):
    # All alignment paths. Keep pending output half-pair and the set of clean
    # types since the most recent interruption. Dirty pairs get full credit.
    peak = 0
    def search(i,pending,seen,score,left):
        nonlocal peak
        if pending is None:
            peak = max(peak,score)
        if i<len(x) and left:
            search(i+1,None if pending is None else -1,set(),score-h,left-1)
        for consume,edit in [(1,0),(1,1),(0,1)]:
            if i+consume>len(x) or edit>left:
                continue
            c = -1 if edit else x[i]
            value = score-h*edit
            if pending is None:
                search(i+consume,c,seen,value,left-edit)
            elif min(c,pending)<0:
                search(i+consume,None,set(),value+10000-b,left-edit)
            else:
                t = 30*pending+c
                extra = 0 if t in seen else 10000-w[t]
                search(i+consume,None,seen|{t},value+extra-b,left-edit)
    # More than n edits cannot yield positive net value, since at most
    # (n+edits)/2 pairs can be emitted and each earns at most 1.
    for j in range(len(x)+1):
        search(j,None,set(),0,len(x))
    return peak


def tiny():
    cases = 0
    queries = []
    for i in range(3):
        w = [((j*7+i*2)%5)*2500 for j in range(900)]
        queries.append((w,[(500,10000),(2000,15000),(4500,22500)]))
    for n in range(1,6):
        for x in itertools.product(range(2),repeat=n):
            y = [direct(x,w,b,h) for w,menu in queries for b,h in menu]
            assert y==price([x],queries)
            cases+=len(y)
    return cases


def main():
    start = time.perf_counter()
    results = dict(tiny=tiny())
    print(results)
    records = json.loads((OUT/"edit.json").read_text())
    weights = json.loads((OUT/"cover.json").read_text())
    src = {}
    for lang in ["EN","FI"]:
        for sep in [""," "]:
            src[lang+str(len(sep))] = [list(g) for x in independent(lang,sep)
                                       for good,g in itertools.groupby(x,lambda v:v>=0) if good]
    src["mixed"] = sum(src.values(),[])
    eye = list(json.loads(Path("data/derived/messages.json").read_text())["messages"].items())
    wires = [dict(eye)[side+str(i//2+1)]["values"][2:]
             for i,side in enumerate(["east","west"]*4+["east"])]
    assert wires==inputs()
    counts = []
    for mask in range(512):
        codes = [x[j]*83+x[j+1] for i,x in enumerate(wires)
                 for j in range((mask>>i)&1,len(x)-1,2)]
        counts.append((len(set(codes)),len(codes)))
    results["range"] = [min(counts),max(counts)]
    for key,rows in src.items():
        low,idx,b,h,H = records[key]["best"]
        w = weights[key][idx]["w"]
        data = f"{b} {h} {H}\n"+" ".join(map(str,w))+"\n"+str(len(rows))+"\n"
        data += "".join(map(row,rows))
        peak,work = map(int,subprocess.check_output(
            ["generated/work_W582/edit_replay"],text=True,input=data).split())
        assert peak==H
        test = [((u*10000-sum(w)-9*H-n*b-1)//h+1) for u,n in counts]
        assert min(test)==low
        results[key] = dict(lower=low,starts=[test[0],test[-1]],work=work,
                            min_mask=test.index(low),sum_weights=sum(w))
        print(key,results[key],time.perf_counter()-start)
    results["seconds"] = time.perf_counter()-start
    (OUT/"edit_replay.json").write_text(json.dumps(results,indent=1)+"\n")


if __name__=="__main__":
    main()
