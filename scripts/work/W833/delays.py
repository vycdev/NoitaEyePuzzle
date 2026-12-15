"""Exact delay exclusions under two separately unrestricted alphabets."""
import subprocess
from model import *
import decision as D
from holes import totals

def native(zs):
    blob='\n'.join([str(len(zs))]+[' '.join(map(str,[len(z)]+z)) for z in zs])
    out=subprocess.check_output([G/'delays'],input=blob.encode()).split()
    return np.array(list(map(int,out[2:])),dtype='i8').reshape(-1,2),np.array(list(map(float,out[:2])))

def direct(zs):
    # Rebuild all disjoint pair indices independently of the native code.
    out=[]
    for d in range(2,max(len(z)//2 for z in zs)*2+1):
        early=[]; late=[]
        for z in zs:
            for j,(x,y) in enumerate(zip(z[::2],z[1::2])):
                if 2*j+1<d: early.append([x,y])
                if 2*j>=d: late.append([x,y,z[2*j-d],z[2*j+1-d]])
        mat=np.array(early).T
        after=np.array(late,dtype='i4').reshape(-1,4).T
        cnt=num=0
        for a,b in [(0,1)]+[(1,i) for i in range(41)]:
            if len(set((np.array([a,b])@mat%41).tolist()))>37: continue
            cnt+=1
            X=np.array([(a,b,c,e) for c in range(41) for e in range(41)],dtype='i4')
            if len(late)<=37: num+=1681
            else:
                Y=np.sort(X@after%41,axis=1)
                num+=int((np.count_nonzero(Y[:,1:]!=Y[:,:-1],axis=1)<37).sum())
        out.append([cnt,num])
    return np.array(out)

def control():
    r=rng('delays')
    cases=[]
    for d in (2,3,7,10,19,32):
        rows=[]
        for p in range(9):
            z=[]
            for j in range(0,24+p,2):
                v=r.randrange(41)
                b=3
                if j>=d and d!=10:
                    b=(7*z[j-d]+11*z[j-d+1])%41
                a=(r.randrange(27)-v*4-b)%41
                z.extend((a+41*r.randrange(2),v+41*r.randrange(2)))
            if p%2: z.append(r.randrange(82))
            rows.append(z)
        got,dur=native(rows)
        assert np.array_equal(got,direct(rows)) and got[d-2,1]>0
        cases.append(dict(lag=d,counts=got.tolist()))
    save('delay_check.json',dict(cases=cases,child_s=D.child(),cpu_s=time.process_time()))

def campaign(kind):
    start=time.perf_counter()
    prevdata=json.loads((R/('hole_'+kind+'.json')).read_bytes())
    prev=totals(kind)+prevdata['cpu_s']+np.array(prevdata['hole_cpu_s'])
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
            counts,cpu=native(zs)
            timing+=cpu
            passed=counts[:,0]
            assert np.all(np.diff(passed)<=0)
            cases[cell.tag]=dict(h=len(counts)+1,checked=int(passed.sum())*1681,
                        last=1+int(np.count_nonzero(passed)),survive=int(counts[:,1].sum()))
            if kind=='eyes' or counts[:,1].any():
                cases[cell.tag].update(prefix=passed[passed>0].tolist(),
                                       hits={k+2:int(v) for k,v in enumerate(counts[:,1]) if v})
            if max(prev+timing)+time.process_time()>limit-3: raise TimeoutError
        results[tag]=cases
        print(tag,sum(c['survive'] for c in cases.values() if c),timing,'total',
              prev+timing+time.process_time(),flush=True)
    save('delay_'+kind+'.json',dict(trials=results,delay_cpu_s=timing.tolist(),child_s=D.child(),**timed(start)))

if __name__=='__main__':
    if sys.argv[1]=='control': control()
    else:
        assert sys.argv[1] in ('eyes','comparisons')
        campaign(sys.argv[1])
