from audit import *
import subprocess

TMP = OUT


def tasks():
    for i in range(24):
        r = rng("cut",i)
        n = 5+i%8
        edges = Counter()
        for j in range(4*n):
            a,b = r.sample(range(n),2)
            if i<8:
                a%=n//2
                b=n//2+b%(n-n//2)
            edges[a,b]+=r.randrange(1,5)
        yield "small"+str(i),n,edges
    for s in [0,1]:
        weights = Counter((a,b) for x in inputs() for a,b in zip(x[s::2],x[s+1::2]))
        yield f"cells{s}",83,weights
        yield f"types{s}",83,dict.fromkeys(weights,1)


def score(edges,part):
    return sum(w for (i,j),w in edges.items() if part[i]=="1" and part[j]=="0")


def main():
    start = time.perf_counter()
    results = {}
    for key,n,edges in tasks():
        data = f"{n+1} {len(edges)} 100000\n"+"".join(
            f"{i+1} {j+1} {w}\n" for (i,j),w in edges.items())
        raw = subprocess.check_output(["generated/work_W582/cut"],input=data,text=True)
        head,proof = raw.split("\n",1)
        done,val,nodes,leaves,part = head.split()
        assert len(part)==n and int(val)==score(edges,part)
        total = sum(edges.values())
        if key.startswith("small"):
            assert int(val)==max(score(edges,p) for p in itertools.product("01",repeat=n))
            if int(key[5:])<8: assert int(val)==total
        else:
            print(key,head,len(proof),time.perf_counter()-start)
            (TMP/(key+".txt")).write_text(proof)
        assert done=="1" and int(leaves)==1+int(nodes)
        left,right = [sum(min(sum(w for ij,w in edges.items() if ij[side]==v),
                              sum(w for ij,w in edges.items() if ij[1-side]==v))
                          for v in range(n)) for side in [0,1]]
        assert left==right
        results[key] = dict(total=total,optimal=int(val),partition=part,branches=int(nodes),
                            degree=(left+1)//2,sha=hashlib.sha256(proof.encode()).hexdigest())
    results["seconds"] = time.perf_counter()-start
    (OUT/"cut.json").write_text(json.dumps(results,indent=1)+"\n")


if __name__=="__main__":
    main()
