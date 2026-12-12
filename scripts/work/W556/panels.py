import time,json,subprocess
from guide import OUT,rng,load,H,S
from spacing import brute

def run(cases):
    args=[]
    for budget,t,d in cases:
        args.append(' '.join(map(str,[budget,t.replace(' ','_'),len(d),*(x for b in d for x in [len(b),*b])])))
    p=subprocess.run(['generated/work_W556/panels'],input='\n'.join(args)+'\n',text=True,capture_output=True,check=True)
    rows=[list(map(int,l.split())) for l in p.stdout.splitlines()]
    assert len(rows)==len(args)
    return rows

def main():
    start=time.monotonic()
    cases=[]
    expected=[]
    d=load()
    for i in range(600):
        r=rng('edge-dp',i)
        n=r.randrange(1,7)
        w=[''.join(r.choices('ABCD',k=r.randrange(1,4))) for j in range(n)]
        size=sum(map(len,w))+r.randrange(7)
        cuts=sorted(r.sample(range(1,size),r.randrange(min(size,6))))
        v=r.choices(range(5),k=size)
        rows=[v[j:k] for j,k in zip([0]+cuts,cuts+[size])]
        exact=brute([x+83*j for j,b in enumerate(rows) for x in b],w)
        cases.append((exact[0],' '.join(w),rows))
        expected.append(exact)
        cases.append((exact[0]-1,' '.join(w),rows))
        expected.append([10000,0])
    for i in range(24):
        r=rng('edge-long',i)
        a=[x for x in range(83) if x!=d['E3'][0]]
        r.shuffle(a)
        text=H+' '+S
        v=[]
        for c in text.replace(' ',''):
            k=ord(c)-65
            v.append(a[k+26*(v[-1:]==[a[k]])])
        assert all(x!=y for x,y in zip(v,v[1:]))
        m=10+4*i
        for bad in range(2):
            q=v.copy()
            if bad:q[4]=q[0]
            cases.append((bad,text,[q[:m],q[m:]]))
            expected.append([bad,1])
    for i,(row,e) in enumerate(zip(run(cases),expected)):
        assert row[:2]==e,(i,cases[i],row,e)
    print('passed',len(cases),flush=True)
    row=run([(19,H+' '+S,[b[1:] for b in d.values()])])[0]
    elapsed=time.monotonic()-start
    print(row,elapsed)
    (OUT/'panels.json').write_text(json.dumps(dict(row=row,seconds=elapsed))+'\n')
if __name__=='__main__':main()
