from replay import *
import subprocess

def run():
    t0=time.perf_counter()
    doc=read()
    arms=pairs(doc)
    alphabet=sorted({c for _,_,a,b in doc.values() for word in a+b for c in word})
    assert len(alphabet)<32
    data=[]
    for row in csv_rows():data.extend([len(row),*row])
    for arm,ps in arms.items():
        data.append(len(ps))
        for i,j in ps:
            _,_,a,c=doc[i];_,_,b,d=doc[j]
            for w in [a,c,b,d]:
                data.append(len(w))
                for v in w:
                    data.extend([len(v),*[alphabet.index(ch)+1 for ch in v]])
            if arm=='exact':data.extend([len(''.join(a)),0])
            else:
                r,=[k for k in range(len(a)) if a[k]!=b[k]]
                data.extend([len(''.join(a[:r])),len(''.join(a[r+1:]))])
    raw=subprocess.check_output(['generated/work_W660/sepcheck'],input=' '.join(map(str,data)).encode())
    lines=iter(raw.splitlines())
    out={}
    for arm in arms:
        a,u,p,k=map(int,next(lines).split())
        rows=[list(map(int,next(lines).split())) for _ in range(k)]
        out[arm]=dict(anchors=a,unspaced=u,localProduct=p,hist=[[w[:-1],w[-1]] for w in rows])
        print(arm,a,u,p,k,sum(r[-1] for r in rows))
    out['seconds']=time.perf_counter()-t0
    (D/'sepcheck.json').write_text(json.dumps(out)+'\n')
    if (D/'separators.json').exists():
        exp=json.loads((D/'separators.json').read_text())
        for arm in arms:
            e=exp[arm]
            e['hist']=[r[:2] for r in e['hist']]
            assert e==out[arm]
if __name__=='__main__':run()
