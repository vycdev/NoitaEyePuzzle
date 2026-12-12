from screen525 import *
import subprocess,itertools

def run(name,points,k,f):
    n=len(points)//3
    inp=f'{n} {k} {f}\n'+''.join(' '.join(map(str,row))+'\n' for row in points)
    return subprocess.check_output(['generated/work_W525/'+name],input=inp,text=True,timeout=600)

def tiny(name):
    # Moment curve in R4: every sign pattern with at most four changes
    # is realized by a polynomial with roots placed at those changes.
    r=rng('moment',0)
    n=6
    patterns=[]
    for j in range(5):
        for cuts in itertools.combinations(range(1,3*n),j):
            m=sum(1<<i for i in range(3*n) if sum(i>=c for c in cuts)%2)
            patterns.extend([m,(1<<(3*n))-1-m])
    passed=[]
    for it in range(20):
        order=r.sample(range(3*n),3*n)
        # integer-scaled coordinates to keep close planes off the tolerance boundary
        points=[[(x-9)/2, (x-9)**2/8, (x-9)**3/64, (x-9)**4/512] for x in order]
        result=run(name,points,1,0)
        assert '0 extra' in result
        observed=int(result.splitlines()[-1].split()[0])
        def mask(ids):return sum(1<<i for i in ids)
        controls=mask(order[n:])
        best=0
        # Enumerate W subsets. Each admissible side must exclude no
        # selected W. Check whether their union can cover all controls.
        for k in range(n,0,-1):
            for ids in itertools.combinations(order[:n],k):
                target=mask(ids)
                a={m&controls for m in patterns if not m&target}
                a=sorted(a,key=lambda x:-bin(x).count('1'))
                if any(x|y==controls for x in a for y in a):
                    best=k
                    break
            if best:break
        assert observed==best and 'possible' in result,(result,best)
        passed.append(best)
    return passed

if __name__=='__main__':
    name=sys.argv[1]
    result={'moment':tiny(name)}
    print(result,flush=True)
    data=json.loads((OUT/'primary.json').read_text())
    for lang in s.BOOK:
        points=[row[j]['z'] for j in range(3) for row in data[lang]['data'][64:]]
        assert all(None not in x for x in points)
        t=time.perf_counter()
        result[lang]=run(name,points,24,3)
        result[lang+'Seconds']=time.perf_counter()-t
        print(lang,result[lang],flush=True)
    (OUT/(name+'.json')).write_text(json.dumps(result)+'\n')
