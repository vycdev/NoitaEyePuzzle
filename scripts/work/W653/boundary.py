from front import *

def scan(f,runs):
    g,b,n=conflicts(runs)
    h,c=sweep(runs)
    assert h==g
    common=clique({v:m&g[1][v] for v,m in g[0].items()})
    ans=dict(common=common,steps={},minimal=[],maximal=[])
    def ask(s,q):
        k=f'{s},{q}'
        if k not in ans['steps']:
            z=f(g,s,q)
            check(z,runs,s,q,n)
            ans['steps'][k]=z
            print(k,z['status'],z['cpu'],flush=True)
        return ans['steps'][k]['status']
    q=len(common)
    while ask(0,q)=='UNSAT':q+=1
    assert ask(0,q)=='SAT'
    s=0
    while True:
        while q and ask(s,q-1)=='SAT':
            q-=1
        if ask(s,q)=='SAT':
            if not s or ask(s-1,q)=='UNSAT':ans['minimal'].append([s,q])
        if not q:break
        assert ask(s,q-1)=='UNSAT'
        if ask(s+1,q-1)=='SAT':ans['maximal'].append([s,q-1])
        s+=1
    return ans

def run(name):
    f=Native(name)
    d=dict(controls=test(f))
    for k,runs in frames().items():
        if name=='typed':
            d[k]=scan(f,runs)
            print(k,d[k]['minimal'],d[k]['maximal'],flush=True)
        else:
            a=json.loads((out/'typed.json').read_text())[k]
            d[k]={}
            g,_=sweep(runs)
            n=sum(len(x)-len(set(x)) for p,i,x in runs)
            for s,q in a['maximal']:
                z=f(g,s,q)
                check(z,runs,s,q,n)
                print(k,s,q,z,flush=True)
                d[k][f'{s},{q}']=z
                assert z['status']!='SAT'
        (out/(name+'.json')).write_text(json.dumps(d,indent=1)+'\n')
    f.close()

if __name__=='__main__':run(sys.argv[1])
