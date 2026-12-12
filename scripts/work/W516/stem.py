"""Context-free necessary conditions for paired NALJASILM windows."""
import json, time, itertools
from collections import Counter
from screen import OUT,inputs,tags,inject,STEM,verse

def vectors():
    for bits in itertools.product((0,1),repeat=7):
        flip = dict(zip(dict.fromkeys(STEM),bits))
        s = tags(STEM)
        t = [a+str(int(i)^flip[a]) for a,i in s]
        yield bits,s+t

def key(w):
    return tuple(sorted(w[i] for i in [1,4]))+tuple(sorted(w[i] for i in [2,7]))

def match(w,z,bank):
    if len(set(w))!=9 or len(set(z))!=9 or key(w)!=key(z):
        return []
    return [bits for bits,t in bank if inject(t,w+z)]

def plants(bank):
    for bits,t in bank:
        seq = [t.index(v) for v in t]
        assert match(seq[:9],seq[9:],bank)==[bits]
        seq[10] = 50
        assert match(seq[:9],seq[9:],bank)==[]

def main():
    start = time.monotonic()
    B,A = inputs()
    X = verse()
    bank = list(vectors())
    plants(bank)
    P = Counter()
    for r in A:
        for i,j in zip(*(range(a,b) for a,b in r["coordinates"])):
            k,l = r["bodies"]
            if i+9<=len(B[k]) and j+9<=len(B[l]):
                P[k,i,l,j]+=1
                P[l,j,k,i]+=1
    count = {"all":Counter(),"A":Counter()}
    passes = []
    windows = [(k,j,b[j:j+9]) for k,b in B.items() for j in range(len(b)-8)]
    for k,i,w in windows:
        for l,j,z in windows:
            if k==l:
                continue
            mult = P[k,i,l,j]
            count["all"]["total"]+=1
            if mult:
                count["A"]["total"]+=mult
            for bits in match(w,z,bank):
                flags = ["pass","flips_"+str(sum(bits))]
                if w==z:
                    flags.append("identical")
                if bits==(0,1,0,0,0,0,0):
                    flags.append("fixed")
                    if j>=12 and inject(tags(X[1][:21]),B[l][j-12:j+9]):
                        flags.append("prefix")
                if i+10<=len(B[k]) and j+10<=len(B[l]):
                    v,u = B[k][i+9],B[l][j+9]
                    if not set([v,u]).intersection(w+z):
                        flags.append("plus_Ä")
                        if v==u:
                            flags.append("plus_Ä_same")
                        if i+11<=len(B[k]) and j+11<=len(B[l]):
                            a,b = B[k][i+10],B[l][j+10]
                            if a!=b and not set([a,b]).intersection(w+z+[v,u]):
                                flags.append("plus_fork")
                for f in flags:
                    count["all"][f]+=1
                    if mult:
                        count["A"][f]+=mult
                passes.append([k,i,l,j,list(bits),flags])
    out = dict(count=count,passes=passes,seconds=time.monotonic()-start)
    print(count,len(passes),out["seconds"])
    (OUT/"stem.json").write_text(json.dumps(out,ensure_ascii=False)+"\n")
if __name__=="__main__":
    main()
