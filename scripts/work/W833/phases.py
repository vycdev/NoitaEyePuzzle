"""Follow-up 2 runner. Phase and subset tests with arbitrary parity."""
from model import *
import subprocess
import decision as D
from collections import Counter

def solve(zs):
    blob='\n'.join(' '.join(map(str,[len(z)]+z)) for z in zs)
    out=subprocess.check_output([G/'phases'],input=blob.encode()).split()
    return int(out[0]),np.array(list(map(float,out[1:])))

def brute(sets):
    best=0
    for phases in product((0,1,-1),repeat=9):
        common=4095
        for p,i in enumerate(phases):
            if i>=0: common&=sets[2*p+i]
        if common.bit_count()>=4: best=max(best,9-phases.count(-1))
    return best

def control():
    r=rng('phase')
    cases=[[r.randrange(4096) for _ in range(18)] for i in range(36)]
    cases.extend([[4095]*18,[0]*18,[15,0]*9,[3,7]*9])
    blob='\n'.join([str(len(cases))]+[' '.join(map(str,row)) for row in cases])
    direct=list(map(brute,cases))
    assert direct==list(map(int,subprocess.check_output([G/'phases','test'],input=blob.encode()).split()))
    plants=[]
    for i in range(24):
        while True:
            M=tuple(r.randrange(41) for _ in range(4))
            if det(M)%41: break
        if i==0: M=(0,1,1,0)
        N=tuple(r.randrange(41) for _ in range(4))
        b=(r.randrange(41),r.randrange(41))
        zs=[]
        support=r.sample(range(41),37)
        for p in range(9):
            h=(i+p)%2
            x=[r.choice(support) for _ in range(117+p)]
            z=forward(x,M,N,b,41)
            # Replace the first plaintext pair by free input through
            # two independently chosen starting ranks, then continue.
            start=[r.randrange(41) for _ in range(2)]
            first=decode(start,M,N,b,41)
            z=forward(first+x[2:],M,N,b,41)
            assert z[:2]==start and decode(z,M,N,b,41)[2:]==x[2:]
            if h: z.insert(0,r.randrange(41))
            zs.append([x+r.randrange(2)*41 for x in z])
        k,_=solve(zs)
        assert k==9
        plants.append(k)
    save('phase_check.json',dict(tiny=direct,plants=plants,child_s=D.child()))

def campaign(kind):
    start=time.perf_counter()
    first=json.loads((R/(kind+'.json')).read_bytes())
    second=json.loads((R/('single_'+kind+'.json')).read_bytes())
    totals=(np.array(first['native_cpu_s'])+first['timing']['cpu_s']+second['cpu_s']+
            np.array(second['join_cpu_s'])+np.array(second['scan_cpu_s']))
    limit=1800 if kind=='eyes' else 600
    results={}
    timing=np.zeros(2)
    for tag,msgs,order,perm in packets(kind):
        cases={}
        for cell in CELLS:
            B=[cell.deck[i] for i in order]+cell.deck[74:]
            zs,bars=trace(cell,B,msgs)
            if bars:
                cases[cell.tag]=None
                continue
            best,cpu=solve(zs)
            timing+=cpu
            cases[cell.tag]=best
            if max(totals+timing)+time.process_time()>limit-3: raise TimeoutError
        results[tag]=cases
        print(tag,Counter(cases.values()),timing,'total',totals+timing+time.process_time(),flush=True)
    save('phase_'+kind+'.json',dict(trials=results,phase_cpu_s=timing.tolist(),child_s=D.child(),**timed(start)))

if __name__=='__main__':
    if sys.argv[1]=='control': control()
    else:
        assert sys.argv[1] in ('eyes','comparisons')
        campaign(sys.argv[1])
