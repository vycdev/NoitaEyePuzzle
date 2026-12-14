"""Follow-up 5. All nonzero initial states with a rounded draw per clock."""
from inputs import *

def controls(source):
    rng=random.Random(754)
    cases=[]
    for a,text,off in source.values():
        for p,g in [(101,2),(257,3),(1009,11),(8191,17),(65537,3),(P,16807)]:
            for d in range(1,5):
                x=rng.sample(range(82),a)
                h=rng.choices([0,2,41,79,80,81],k=a+1)
                i=rng.choice(off)
                w=text[i:i+80]
                z=model(w,x,h,d)
                seam=pow(g,-1,p)*((p-1)//2)%p
                for s in [1,p-1,seam,p-seam,rng.randrange(1,p),0]:
                    if s:
                        y=[(v+((81*(s*pow(g,t+1,p)%p)+p//2)//p))%82 for t,v in enumerate(z)]
                    else:y=rng.choices(range(82),k=80)
                    cases.append(line([p,g,s,a,d,*w,*y]))
    buf=line([len(cases)])+''.join(cases)
    log,rc=run_native([G/'orbit','C'],buf)
    print(log)
    assert not rc
    return dict(cases=len(cases),log=log,input_sha256=sha(buf.encode()))

def prepare():
    tr=prior.eyes()
    return {f'{deck}_c{st}_{p}':tr[f'{deck}-SD-c{st}'][i][:80] for deck in ('D','D9')
             for st in (1,3) for p,i in [('E1',0),('E4',6)]}

def run(mode):
    source=books()
    ctrl=controls(source)
    if mode=='C':return
    menu=prepare()
    buf=''.join(map(line,menu.values()))+''.join(l+' '+bookbuf(source[l]) for l in ['FI','EN'])
    t=time.perf_counter()
    log=G/('orbit'+mode+'.log')
    with log.open('wb') as f:
        res=subprocess.run([G/'orbit',mode],input=buf.encode(),stdout=f)
    elapsed=time.perf_counter()-t
    assert res.returncode in (0,2),res
    records={}
    for ln in log.read_text().splitlines():
        lang,d,*r=ln.split()
        if lang=='cap':
            print(ln)
            break
        stats=np.array(r[:-13],dtype='i8').reshape(8,7)
        assert np.all(stats[:,0]==len(source[lang][2]))
        joins=np.array(r[-13:-1],dtype='i8').reshape(4,3)
        print(lang,d,stats.sum(axis=0),max(stats[:,3]),joins.sum(axis=0),r[-1])
        records[lang+d]=dict(stats=stats.tolist(),joins=joins.tolist(),cpu=float(r[-1]))
    data=dict(cases=records,wall_s=elapsed,rc=res.returncode,controls=ctrl,input_sha256=sha(buf.encode()),
        traces=list(menu),columns=['starts','empty','box_volume','max_box','inside','exact_cycles','distinct_pass'])
    save('orbit'+mode,data)

def compare():
    a,b=[json.loads((OUT/('orbit'+m+'.json')).read_bytes()) for m in 'AB']
    assert a['input_sha256']==b['input_sha256']
    assert not a['rc'] and not b['rc'] and len(a['cases'])==len(b['cases'])==8
    for key,u in a['cases'].items():
        v=b['cases'][key]
        assert u['joins']==v['joins']
        assert all(j[-1]==0 for j in v['joins'])
        assert [(r[0],r[-1]) for r in u['stats']]==[(r[0],r[-1]) for r in v['stats']]
    for data in [a,b]:
        stats=np.array([r for c in data['cases'].values() for r in c['stats']],dtype='i8')
        print(stats.sum(axis=0),int(stats[:,0].sum())*(P-1),stats[:,3].max())
if __name__=='__main__':
    if sys.argv[1]=='compare':compare()
    else:run(sys.argv[1])
