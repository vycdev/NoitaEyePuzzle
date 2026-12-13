from test import *
def main():
    t=time.monotonic()
    with (B/'cases').open() as f:
        lines=subprocess.check_output([B/'relax'],stdin=f,text=True).splitlines()
    assert len(lines)==900
    rows=[list(map(int,r.split())) for r in lines]
    out=[]
    runs=books()
    _,qs=base.eyes()
    for l in range(2):
        for p,q in enumerate(qs):
            group=[x for x in rows if x[0]==l and x[2]==p]
            assert len(group)==50
            d=dict(lang=['EN','FI'][l],panel=base.names[p],ranks=len(set(q)),starts=sum(x[3] for x in group))
            for key,j in zip(['two','boundary','loose'],[4,6,8]):
                x=max(group,key=lambda x:x[j])
                d[key]=[x[j],x[1],x[j+1]]
            for a,law in enumerate(laws):
                j=10+3*a
                x=max(group,key=lambda x:x[j+1])
                k,s=x[j+1:j+3]
                y=stream(runs[50*l+x[1]-1],a)[s:s+len(q)]
                assert k==next((i for i in range(len(q)) if y[q.index(q[i])]!=y[i]),len(q))
                d[law]=[sum(x[j] for x in group),k,x[1],s]
            out.append(d)
            print(d)
    (O/'relax.json').write_text(json.dumps(out,indent=2)+'\n')
    print(time.monotonic()-t)
if __name__=='__main__':main()
