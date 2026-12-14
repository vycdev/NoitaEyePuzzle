from residual import *

def ask(name,a,k):
    x=json.loads((out/'laneprices.json').read_text())[name]
    lam=Fraction(x['lam']).limit_denominator(10000)
    unit=lam.denominator
    w={int(j):round(t*unit) for j,t in x['dual'].items()}
    v=sorted(w)
    rows=[''.join(str((a.h[0][i]>>j&1)+2*(a.h[1][i]>>j&1)) for j in v) for i in v]
    masks=sorted(''.join(str(int(j in c)) for j in v) for c in a.alt)
    params=[len(v),len(masks),unit,lam.numerator,k,*[w[i] for i in v],*rows,*masks]
    lines=subprocess.check_output([tmp/'lanes'],input=' '.join(map(str,params)),text=True).splitlines()
    st,n,legal,calls,sec=lines[0].split()
    d=dict(k=k,status=int(st),enumerated=int(n),legal=int(legal),nodes=int(calls),cpu=float(sec))
    print(name,d,flush=True)
    if st=='1':
        groups=[]
        for line in lines[1:]:
            t,c,*ids=map(int,line.split())
            m=sum(1<<v[j] for j in ids)
            typ=[t for t in (0,1) if all(not a.g[t][i]&m for i in bits(m))]
            assert typ
            groups.append((m,c,typ))
        z=object.__new__(Classes)
        z.a=a
        z.cuts=[sum(1<<j for j in c) for c in a.cuts]
        z.extended=0
        y=z.fill(groups,sum(1<<i for i in v if not w[i]))
        if y:
            solution=sorted([(typ[0],c,list(bits(m))) for m,c,typ in y])
            route={i:j for j,(_,_,v) in enumerate(solution) for i in v}
            route.update(dict.fromkeys(a.g[0].keys()-route.keys(),0))
            s=sum(t==0 for t,c,v in solution)
            ev=simulate(a.runs,route,s)
            assert ev['peak']==[c for t,c,v in solution] and sum(ev['peak'])==30 and len(solution)<=k
            d.update(route=route,events=ev,s=s)
    return d

if __name__=='__main__':
    data={}
    for name,r in frames().items():
        if name=='M':continue
        inst=Instance(r)
        data[name]=[]
        for k in range(26 if name=='body' else 21,28):
            z=ask(name,inst,k)
            data[name].append(z)
            (out/'lanes.json').write_text(json.dumps(data,indent=1)+'\n')
            if z['status']!=0:break
