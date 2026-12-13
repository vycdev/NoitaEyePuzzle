from screen import sources,base,rng,NAMES,OUT
from gap import groups,bulk
from anchor import candidates
from replay import windows,read
import itertools as it,time,json,subprocess,resource,sys

def inputs(t,m):
    x=base.eyes()
    for i in range(1,25):
        r=rng('order'+str(m),i)
        symbols=r.sample(range(83),83)
        names=dict(zip(dict.fromkeys(sum(t,[])),symbols))
        y=[[],[]];a=[]
        for j,w in enumerate(t):
            row=y[j//6]
            row.extend(r.sample(symbols[-20:],r.randrange(3)))
            a.append(len(row))
            row.extend(names[c] for c in w)
        yield (i,m,0,1,a[2],a[6]),y
        y=[row[:] for row in y]
        y[1][a[6]+1]=y[1][a[6]]
        yield (i+24,m,0,1,a[2],a[6]),y
    X=windows(read(),6)
    d=[]
    for p,i,q,j,z in candidates(X,X):
        if len(set(zip('SILMINSILMÄN',z)))==len(set(z)):
            h,k=NAMES.index(p),NAMES.index(q)
            d.append(((0,m,h,k,i,j),[x[h],x[k]]))
    assert len(d)==30
    yield from d

def check(t,y,pos,order,budget):
    assert pos.count(-1)==budget
    w=[];z=[];outside=set();hits=0
    for i,j in enumerate(pos):
        if j<0:continue
        for k in range(i//6*6,i):
            if pos[k]<0:continue
            assert pos[k]+len(t[k])<=j or (not order and j+len(t[i])<=pos[k])
        u=y[i//6][j:j+len(t[i])]
        assert len(u)==len(t[i])
        w+=t[i];z+=u
        if i<6 and i!=2:outside.update(u)
        if i>6:hits+=sum(v in outside for v in u)
    assert hits>=2 and len(set(zip(w,z)))==len(set(z))
    assert y[0][pos[2]:pos[2]+4]==y[1][pos[6]:pos[6]+4]

def run(replay):
    start=time.monotonic()
    def limit():resource.setrlimit(resource.RLIMIT_CPU,(600,600))
    proc=subprocess.Popen([bulk/'words']+(['verify'] if replay else []),stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,preexec_fn=limit)
    data=[]
    for m in range(2):
        t=groups(sources()[1],m)
        codes={}
        seq=[[codes.setdefault(c,len(codes)) for c in w] for w in t]
        cases=list(inputs(t,m))
        for order in [1,0]:
            for budget in range(11):
                total=good=visits=0;example=None;counts=[]
                for key,y in cases:
                    if budget and key[0]:continue
                    f=proc.stdin
                    print(*key,order,budget,file=f)
                    for w in seq+y:print(len(w),*w,file=f)
                    f.flush()
                    n,k,nodes,*pos=map(int,proc.stdout.readline().split())
                    if k:
                        assert pos[2]==key[4] and pos[6]==key[5]
                        check(t,y,pos,order,budget)
                    if key[0]:
                        assert (k>0)==(key[0]<=24)
                        continue
                    total+=n;good+=k;visits+=nodes
                    counts.append([n,k])
                    if k and not example:example=[key,pos]
                d=dict(m=m,order=order,budget=budget,total=total,good=good,visits=visits,first=example)
                print(d,flush=True)
                d['byAnchor']=counts;data.append(d)
                if good:break
    proc.stdin.close();assert proc.wait()==0
    if replay:
        orig=json.loads((OUT/'words.json').read_text())['results']
        assert len(orig)==len(data) and all(a['byAnchor']==b['byAnchor'] for a,b in zip(orig,data))
    out=OUT/('words_check.json' if replay else 'words.json')
    out.write_text(json.dumps(dict(results=data,seconds=time.monotonic()-start))+'\n')
if __name__=='__main__':run(len(sys.argv)>1)
