"""Full support bound, no unknown-parameter selection."""
from time import monotonic
import json
import subprocess
from main import OUT, TMP, KEYS, ALPHABET, eyes, books


def counts(rows,flag):
    data=[flag,len(rows)]
    for line in rows:
        data.extend([len(line),*line])
    s=subprocess.check_output([str(TMP/"affine")],text=True,input=" ".join(map(str,data))+"\n")
    return [list(map(int,r.split())) for r in s.splitlines()]


def example(book,rows,X):
    out=[]
    a,b=KEYS[0]
    for s,target in zip(book,rows):
        p,q=13,75
        line=[]
        for t,c in enumerate(s[:len(target)]):
            x=ALPHABET.index(c)
            z=(x+(ord(a[t%16])-64)*p+(ord(b[t%14])-64)*q)%83
            line.append((z-41)*pow(23,-1,83)%83)
            p,q=q,(x if X else z)
        out.append(line)
    return out


def main():
    start=monotonic()
    rows=eyes()[2]
    result={"tiny":counts([r[:19] for r in rows[3:5]],0)}
    for lang,book in books():
        for i,m in enumerate("XY"):
            stats=counts(example(book,rows,m=="X"),0)
            assert stats[i][1]>0
            result[lang+m]=stats
    print(result,flush=True)
    result["actual"]=counts(rows,1)
    result["seconds"]=monotonic()-start
    print(result["actual"],result["seconds"])
    (OUT/"affine.json").write_text(json.dumps(result)+"\n")


if __name__=="__main__":
    main()
