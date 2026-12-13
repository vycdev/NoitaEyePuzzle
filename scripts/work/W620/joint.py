from check import *
import subprocess
from itertools import permutations

PUNCT=".,:;!?-'\"()"


def alphabet(punct):
    return ''.join('1' if c.isalpha() or c==' ' or (punct and c in PUNCT) else '0' for c in A)


def query(w,v,l,k,rot=None,punct=False):
    keys=sorted(zip(v,l,rot or v))
    answers=[]
    for d in (1,-1):
        inputs=[len(l),k,d,alphabet(punct)]+[x for row in keys for x in row]
        inputs.extend(x for row in w for x in [len(row),*row])
        raw=subprocess.check_output([BULK/'joint'],input=' '.join(map(str,inputs)),text=True)
        answers.append(list(map(int,raw.split())))
    a,b=answers
    assert a[0]==b[0] and a[2:]==b[2:]
    return [k,a[0],a[1],b[1],a[2:]]


def tiny():
    for i in range(24):
        g=rng('joint',i)
        l=L[:4+i%3]
        v=l if i%2 else S[:len(l)]
        wires=[bytes(g.randrange(83) for _ in range(g.randrange(10,21))) for _ in range(9)]
        best=0
        for seq in permutations(range(len(l))):
            scores=[]
            for w in wires:
                p=bytearray(len(w))
                src=iter(w)
                for j in sorted(range(len(l)),key=lambda j:v[seq[j]]):
                    cells=deque(range(j,len(w),len(l)))
                    cells.rotate(-v[seq[j]])
                    for u in cells:
                        p[u]=(next(src)-l[seq[j]])%83
                scores.append(score(p))
            best=max(best,sorted(scores)[-3])
        assert query(wires,v,l,best)[1]==1 and query(wires,v,l,best+1)[1]==0


if __name__=='__main__':
    start=time.monotonic()
    tiny()
    report={}
    w=labels()
    for name,v in [('len',L),('sum',S)]:
        data=[]
        lo=max(sorted(score(other(x,a)) for x in w)[-3] for a in MENU if a[0]==name)
        hi=sorted(row[0 if name=='len' else 2][0] for row in
                  json.loads((OUT/'bounds.json').read_text())['rows'])[-3]+1
        for k in range(hi,lo-1,-1):
            row=query(w,v,L,k)
            print(name,row,time.monotonic()-start)
            data.append(row)
            if row[1]!=0:
                break
        report[name]=data
    report['seconds']=time.monotonic()-start
    (OUT/'joint.json').write_text(json.dumps(report)+'\n')
