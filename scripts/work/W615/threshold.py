"""Independent maximum-threshold evaluator. Run audit first."""
import itertools as it,json,subprocess,sys,time
from collections import Counter
import crib as c
from middle import batch,cases


def patterns(i):
    w={}
    r=c.rng('text',i)
    for k in c.A+c.B:
        if k not in w:
            z=list(k)
            if i:r.shuffle(z)
            w[k]=''.join(z)
    def tag(z):
        t=''
        for v in z: t+=v.lower() if t.endswith(v) else v
        return t
    out=[]
    for mask in range(32):
        parts=[w[z] for j,z in enumerate(c.B) if j>=5 or mask>>j&1]
        z=''.join(parts)
        for h,b in enumerate([z,z[::-1],''.join(reversed(parts))]):
            t=tag(''.join(w[k] for k in c.A))+tag(b)
            if len(t)>=33: out.append((mask,h,t))
    return sorted(out,key=lambda a:len(a[2]))


def execute(x,p,full=False):
    data=[f'{len(x)} {len(p)} {int(full)}']
    for y in x: data.append(' '.join(map(str,[len(y)]+y)))
    data.extend(t for _,_,t in p)
    proc.stdin.write('\n'.join(data)+'\n')
    proc.stdin.flush()
    hits={}
    while True:
        line=proc.stdout.readline().strip()
        assert line
        if line=='end': return hits
        i,u,v,*slots=map(int,line.split())
        t=p[i][2]
        assert len(t)==len(slots)
        for j,s in enumerate(slots):
            if j and (j!=11 or u==v): assert slots[j-1]<s
        y=[x[u if j<11 else v][s] for j,s in enumerate(slots)]
        assert c.code(t)==c.code(y)
        hits[i,u,v]=slots


def audit(x):
    p=patterns(0)
    assert set(p)==set(t for t in cases() if len(t[2])>=33)
    result=execute(x,p,True)
    receipt=json.loads((c.OUT/'middle.json').read_text())
    for i,(m,h,t) in enumerate(p):
        for j,g in enumerate(receipt['results'][str(m)+'_'+str(h)]['grades']):
            assert ((i,j//9,j%9) in result)==(g=='2')
    print('actual',len(p),len(result),flush=True)
    for i in range(1,151):
        r=c.rng('threshold',i)
        n=r.randrange(3,10)
        t=''.join(r.choices('ABCD',k=n))
        y=r.choices(range(5),k=n+3)
        ok=any(c.code(z)==c.code(t) for z in it.combinations(y,n))
        assert bool(execute([y],[(0,0,t)]))==ok
    count=0
    for i in range(1,5):
        for arm in ['N','text']:
            y=c.shuffle(x,i) if arm=='N' else x
            menu=patterns(i if arm=='text' else 0)
            sub=[menu[j] for j in c.rng('sub'+arm,i).sample(range(len(menu)),4)]
            sub.insert(0,menu[0])
            actual=execute(y,sub,True)
            jobs=[(y[u],y[v] if v!=u else [],t) for _,_,t in sub for u,v in it.product(range(9),repeat=2)]
            for j,(grade,w) in enumerate(batch(jobs)):
                assert ((j//81,j%81//9,j%9) in actual)==(grade==2)
            count+=len(jobs)
    return dict(actual=len(p)*81,tiny=150,null=count)


if __name__=='__main__':
    start=time.monotonic()
    arm=sys.argv[1]
    packet=c.eyes()
    with subprocess.Popen(['generated/work_W615/threshold'],stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE,text=True) as proc:
        if arm=='audit':
            out=audit(packet)
        else:
            assert arm in ('N','text')
            out=dict(hits=[],trials=999)
            for i in range(1,1000):
                p=patterns(i if arm=='text' else 0)
                hit=execute(c.shuffle(packet,i) if arm=='N' else packet,p)
                if hit: out['hits'].append(i)
                if i%50==0 or i in (1,5): print(i,len(out['hits']),time.monotonic()-start,flush=True)
            out['p']=(len(out['hits'])+1)/1000
        proc.stdin.close()
    out['seconds']=time.monotonic()-start
    print(arm,out['seconds'],out.get('p'))
    (c.OUT/('threshold_'+arm+'.json')).write_text(json.dumps(out,indent=1)+'\n')
