"""Follow-up 6. Drop both initial outputs and test a third older rank."""
import subprocess
from model import *
import decision as D
from holes import totals

def native(zs):
    # Reorder whole panels to put the two longest distinct openings first.
    ordered=sorted(zs,key=len,reverse=True)
    raw='\n'.join([str(len(zs))]+[' '.join(map(str,[len(z)]+z)) for z in ordered])
    out=subprocess.check_output([G/'extra'],input=raw.encode()).split()
    return list(map(int,out[2:])),np.array(list(map(float,out[:2])))

def oracle(zs):
    rows=np.array([z[i-4:i+2] for z in zs for i in range(4,len(z)-1,2)],dtype='i4')
    # Direct dot products and sort for each coefficient row.
    other=np.array([(e,0) for e in range(41)]+[(0,e) for e in range(1,41)],dtype='i4')
    suffix=np.repeat(np.array(list(product(range(41),repeat=2)),dtype='i4'),81,axis=0)
    co=np.column_stack([np.tile(other,(1681,1)),suffix])
    hist=np.zeros(3,dtype='i8')
    base=co@rows[:,:4].T
    for a,b in [(0,1)]+[(1,i) for i in range(41)]:
        vals=np.sort((base+a*rows[:,4]+b*rows[:,5])%41,axis=1)
        good=(np.count_nonzero(vals[:,1:]!=vals[:,:-1],axis=1)<37).reshape(1681,81)
        hist+=[good[:,0].sum(),good[:,1:41].sum(),good[:,41:].sum()]
    return hist.tolist()

def practice(r,which,lengths):
    a,b=r.randrange(1,41),r.randrange(41)
    c,d=r.randrange(1,41),r.randrange(1,41)
    e=0 if which==0 else r.randrange(1,41)
    common=r.sample(range(41),30)
    zs=[]
    for size in lengths:
        z=[r.randrange(82) for _ in range(4)]
        while len(z)+2<=size:
            y=r.randrange(82)
            x=(r.choice(common)-b*y-c*z[-2]-d*z[-1]-e*z[-4+(which==2)])*pow(a,-1,41)%41
            z.extend([x+r.randrange(2)*41,y])
        if size%2: z.append(r.randrange(82))
        zs.append(z)
    return zs

def control():
    r=rng('extra')
    totals=[]
    for lengths in [(51,48,39)]+[(101,122,107,113,126,133,103,116,117)]*3:
        which=max(0,len(totals)-1)
        zs=practice(r,which,lengths)
        hits,cpu=native(zs)
        if not totals: assert hits==oracle(zs)
        assert hits[which]>0
        totals.append(hits)
    save('extra_check.json',dict(totals=totals,child_s=D.child(),cpu_s=time.process_time()))

def budget(kind):
    prev=totals(kind)
    for p in ('hole','delay'):
        packet=json.loads((R/(p+'_'+kind+'.json')).read_bytes())
        prev+=packet['cpu_s']+np.array(packet[p+'_cpu_s'])
    return prev

def campaign(kind):
    start=time.perf_counter()
    prev=budget(kind)
    limit=1800 if kind=='eyes' else 600
    results={}
    timing=np.zeros(2)
    capped=False
    for tag,msgs,order,perm in packets(kind):
        cases={}
        for cell in CELLS:
            B=[cell.deck[i] for i in order]+cell.deck[74:]
            zs,bars=trace(cell,B,msgs)
            if bars:
                cases[cell.tag]=None
                continue
            hits,cpu=native(zs)
            timing+=cpu
            cases[cell.tag]=hits
            if max(prev+timing)+time.process_time()>limit-6:
                capped=True
                break
        results[tag]=cases
        print(tag,sum(sum(c) for c in cases.values() if c),timing,'total',
              prev+timing+time.process_time(),flush=True)
        if capped: break
    save('extra_'+kind+'.json',dict(trials=results,extra_cpu_s=timing.tolist(),child_s=D.child(),
                                    capped=capped,**timed(start)))

if __name__=='__main__':
    if sys.argv[1]=='control': control()
    else:
        assert sys.argv[1] in ('eyes','comparisons')
        campaign(sys.argv[1])
