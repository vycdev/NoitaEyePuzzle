"""Cross-block matrix characterization for arbitrary relative stem phase."""
from replay import OUT,rebuild,matrix,code,WORDS
from collections import Counter
import json,time
from pathlib import Path

def check(w,z):
    if len(set(w))<9 or len(set(z))<9:
        return
    # A and L must each occupy a permutation matrix. A singleton
    # can have an empty row or its aligned entry, nothing else.
    links = [z.index(x) if x in z else -1 for x in w]
    if sorted([links[1],links[4]])!=[1,4] or sorted([links[2],links[7]])!=[2,7]:
        return
    if any(links[i] not in [-1,i] for i in [0,3,5,6,8]):
        return
    return [int(links[i]!=i) for i in [0,1,2,3,5,6,8]]

def main():
    start = time.monotonic()
    report = json.loads((OUT/"stem.json").read_text())
    A = json.loads(Path("results/eye_passage_context_atlas_20261029/ATLAS.json").read_text())["rows"]
    B = rebuild()
    n,passed = 0,[]
    fixed = matrix(code(WORDS[0][:9])+code(WORDS[1][:21])[12:])
    for k,u in B.items():
        for l,v in B.items():
            if k==l:
                continue
            for i in range(len(u)-8):
                w = u[i:i+9]
                for j in range(len(v)-8):
                    n+=1
                    z = v[j:j+9]
                    assert matrix(w+z)!=fixed if w[1]==z[4] else True
                    bits = check(w,z)
                    if bits is None:
                        continue
                    assert matrix(w+z)!=fixed
                    flags = ["pass","flips_"+str(sum(bits))]
                    if not any(bits):
                        flags.append("identical")
                    for size in (10,11):
                        a,b = u[i:i+size],v[j:j+size]
                        if min(len(a),len(b))<size:
                            break
                        # Materialize target equality for both possible Ä phases.
                        left = list(range(size))
                        right = [9+t if t in [0,3,5,6,8] and bits[[0,1,2,3,5,6,8].index(t)] else t
                                 for t in range(9)]
                        right = [x+20 if x>=9 else x for x in right]
                        if bits[1]:
                            right[1],right[4] = 4,1
                        if bits[2]:
                            right[2],right[7] = 7,2
                        variants = [matrix(left+right+[e]+([50] if size==11 else [])) for e in [9,40]]
                        test = matrix(a+b)
                        if test in variants:
                            flags.append("plus_Ä" if size==10 else "plus_fork")
                            if size==10 and test==variants[0]:
                                flags.append("plus_Ä_same")
                    passed.append([k,i,l,j,bits,flags])
    assert n==report["count"]["all"]["total"] and sorted(passed)==sorted(report["passes"])
    nA = 0
    for row in A:
        k,l = row["bodies"]
        for d in range(row["length"]):
            i,j = [a+d for a,b in row["coordinates"]]
            if i+9<=len(B[k]) and j+9<=len(B[l]):
                assert check(B[k][i:i+9],B[l][j:j+9]) is None
                nA+=2
    assert report["count"]["A"]=={"total":nA}
    out = dict(pairs=n,registered=nA,verified=len(passed),seconds=time.monotonic()-start)
    print(out)
    (OUT/"check_stem.json").write_text(json.dumps(out)+"\n")
if __name__=="__main__":
    main()
