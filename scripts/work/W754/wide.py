"""Follow-up 6. Full nonzero-state covers, E1 only, any positive lag."""
from inputs import *
from orbit import prepare

def controls(src):
    cases=[]
    rng=random.Random(754)
    for a,text in src.values():
        for d in (1,4,10,19,32,79,80):
            for p,g in ((101,2),(257,3),(1009,11),(P,16807)):
                for f in (0,1):
                    s=rng.choice([1,p-1,rng.randrange(1,p),pow(g,-1,p)*((p-1)//2)%p])
                    i=rng.randrange(1,len(text)-79)
                    while text[i-1]==a-1:i=rng.randrange(1,len(text)-79)
                    w=text[i:i+80]
                    x=rng.sample(range(82),a)
                    h=rng.choices([0,2,41,79,80,81],k=a+1)
                    z=model(w,x,h,d)
                    y=[]
                    for t,v in enumerate(z):
                        state=s*pow(g,t+1,p)%p
                        r=(82*state)//p if f else (81*state+p//2)//p
                        y.append((v+r)%82)
                    cases.append(line([a,d,f,p,g,s,*w,*y]))
    buf=line([len(cases)])+''.join(cases)
    log,rc=run_native([G/'orbit','CX'],buf)
    print(log)
    assert rc==0
    return dict(cases=len(cases),log=log,input_sha256=sha(buf.encode()))

def run(mode):
    source=books()
    src={}
    for lang in ('FI','EN'):
        a,text,_=source[lang]
        src[lang]=(a,text)
        src[lang+'ns']=(a-1,text.replace(bytes([a-1]),b''))
    ctrl=controls(src)
    if mode=='C':return
    tr={k:v for k,v in prepare().items() if k.endswith('E1')}
    data=''.join(map(line,tr.values()))+''.join(line([name,a,len(text)])+line(text) for name,(a,text) in src.items())
    t=time.perf_counter()
    path=G/('wide'+mode+'.log')
    with path.open('w') as f:
        r=subprocess.run([G/'orbit',mode+'X'],input=data.encode(),stdout=f)
    elapsed=time.perf_counter()-t
    assert r.returncode in (0,2)
    end={}
    for ln in path.read_text().splitlines():
        lang,count,size,cpu,*vals=ln.split()
        hist=list(map(int,vals[-41:]))
        totals=np.array(vals[:-41],dtype='i8').reshape(8,7)
        assert int(size)==len(src[lang][1])-79 and sum(hist)==int(count)
        assert np.all(totals[:,0]==sum(i*v for i,v in enumerate(hist)))
        end[lang]=dict(count=int(count),size=int(size),cpu=float(cpu),hist=hist,stats=totals.tolist())
    for name,e in end.items():
        print(name,e['count'],e['cpu'],np.sum(e['stats'],axis=0))
    save('wide'+mode,dict(controls=ctrl,rc=r.returncode,wall_s=elapsed,input_sha256=sha(data.encode()),
         traces=[m+'_'+k for m in 'RF' for k in tr],columns=['covers','empty','volume','max_box','inside','exact','pass'],
         results=end))

def compare():
    a,b=[json.loads((OUT/('wide'+m+'.json')).read_bytes()) for m in 'AB']
    assert a['input_sha256']==b['input_sha256'] and not (a['rc'] or b['rc'])
    assert len(a['results'])==len(b['results'])==4
    for k,r in a['results'].items():
        s=b['results'][k]
        assert s['count']==r['count']==r['size'] and r['hist']==s['hist']
        assert all(not l[-1] for l in r['stats']+s['stats'])
    for data in (a,b):
        for first in (0,4):
            q=np.array([v for r in data['results'].values() for v in r['stats'][first:first+4]],dtype='i8')
            print(first,q.sum(axis=0),q[:,3].max())
if __name__=='__main__':
    if sys.argv[1]=='compare':compare()
    else:run(sys.argv[1])
