from edit import *

def generate(xs):
    runs=[''.join(t for _,t in r) for l,c in [('EN',False),('FI',False),('EN',True)] for r in book(l,c)]
    alphabet=sorted(set(''.join(runs)))
    encoded=[s.translate(str.maketrans(''.join(alphabet),''.join(chr(65+i) for i in range(len(alphabet))))) for s in runs]
    summary=[]
    for p,x in enumerate(xs):
        n=len(x)-1
        data={};counts=Counter()
        if p in (4,5,6):
            rows=json.loads((D/(names[p]+'.edits')).read_text())
            # No wildcard deletion of a source letter can alias an intact
            # copy at lower cost without that intact string itself passing.
            # Add intact hits explicitly in case dedup kept a deletion first.
            for lang in ['EN','FI','ENclean']:
                rr=json.loads((O/'offsets.json').read_text())[lang]['panels'][p][0]
                starts=set(map(tuple,rr['starts']))
                for r,line,j in starts:
                    b=book(lang[:2],lang.endswith('clean'))[r-1]
                    a=sum(len(s) for i,s in b if i<line)+j
                    rows.append((r-1+50*['EN','FI','ENclean'].index(lang),a,0,n))
        else:
            rows=[t[1:] for t in run(emit(p,x,encoded))]
        for r,a,d,q in rows:
            s=apply(encoded[r],n,a,d,q)
            cost=int(not (d==0 and q==n))
            if s not in data or data[s][0]>cost:data[s]=(cost,r,a,d,q)
            counts[cost]+=1
        keys=sorted(data,key=lambda a:data[a][0])
        sizes=[sum(v[0]==c for v in data.values()) for c in (0,1)]
        with (D/(names[p]+'.pool')).open('w') as f:
            print(n,*sizes,*x,file=f)
            for s in keys:print(s,file=f)
        (D/(names[p]+'.loc')).write_text(json.dumps([data[s] for s in keys]))
        print(names[p],sizes,flush=True)
        summary.append(sizes)
    return summary

def interpret(xs,sizes,receipts):
    ok={};evidence=[]
    for a,b,i,j,u,v in receipts:
        ok[a,b,i,j]=u>=0
        if u<0:continue
        obs=[];coord=[]
        for p,c,k in [(a,i,u),(b,j,v)]:
            k+=sizes[p][0]*c
            coord.append(json.loads((D/(names[p]+'.loc')).read_text())[k])
            s=(D/(names[p]+'.pool')).read_text().splitlines()[k+1]
            obs.extend(z for z in triples(xs[p],s) if z[0]!='?')
        complete(obs,0)
        evidence.append([a,b,i,j,coord])
    assert len(ok)==144
    def allowed(v):
        return all(ok[a,b,v[a],v[b]] for a,b in it.combinations(range(9),2) if max(v[a],v[b])<2)
    scores=Counter();first={}
    for v in it.product(range(3),repeat=9):
        if allowed(v):
            scores[sum(v)]+=1
            first.setdefault(sum(v),v)
    def fill(active,sol):
        if not active:return Counter([sum(sol.values())])
        b=active[-1]
        z=Counter()
        for c in range(2):
            if all(ok[b,a,c,i] for a,i in sol.items()):z.update(fill(active[:-1],{**sol,b:c}))
        return z
    other=Counter()
    for mask in range(512):
        active=list(ones(mask))
        for cost,count in fill(active,{}).items():other[cost+2*(9-len(active))]+=count
    assert scores==other
    return dict(sizes=sizes,pairs=evidence,assignment_counts=scores,minimum=min(scores),example=first[min(scores)])
if __name__=='__main__':
    xs=paths();start=time.monotonic()
    if 'reuse' not in sys.argv:
        sizes=generate(xs)
        (D/'sizes.json').write_text(json.dumps([sizes,time.monotonic()-start]))
    sizes,elapsed=json.loads((D/'sizes.json').read_text())
    start=time.monotonic()
    lines=subprocess.check_output([str(D/'cross'),*[str(D/(k+'.pool')) for k in names]],text=True)
    report=interpret(xs,sizes,[list(map(int,s.split())) for s in lines.splitlines()])
    report['seconds']=time.monotonic()-start+elapsed
    print(report['minimum'],len(report['pairs']))
    (O/'bound.json').write_text(json.dumps(report)+'\n')
