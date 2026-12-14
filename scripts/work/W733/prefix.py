"""64-clock, 30-slot decision only. Exact low-overlap branch. No placement output."""
import itertools
from collections import Counter
from shared import *
from projection import childtime
import subprocess

def masks(row,P):
    return [sum(1<<(x%P) for x in set(row) if x%2==r) for r in range(2)]

def controls(exe):
    # Directly enumerate every relative translation in Z/6. Keep orientation.
    subs=[set(i for i in range(6) if b>>i&1) for b in range(1,64)]
    lines=[]
    truth=[]
    for left,right in itertools.product(subs,repeat=2):
        counts=set()
        for k in range(6):
            w=left|{(x+k)%6 for x in right}
            counts.add((len(w),len({x%3 for x in w})))
        for A in range(1,7):
            for q in range(4):
                lines.append(' '.join(map(str,[2,A,q]+masks(left,3)+masks(right,3))))
                truth.append((int(any(n<=A and n-p<=q for n,p in counts)),int(any(p<=A for n,p in counts))))
    rng=random.Random(733)
    for _ in range(800):
        W=rng.choices(subs,k=4)
        A=rng.randint(1,6)
        q=rng.randrange(4)
        poss=proj=False
        for ds in itertools.product(range(6),repeat=3):
            union=W[0].union(*({(x+d)%6 for x in row} for d,row in zip(ds,W[1:])))
            p=len({x%3 for x in union})
            poss|=len(union)<=A and len(union)-p<=q
            proj|=p<=A
        lines.append(' '.join(map(str,[4,A,q]+sum([masks(row,3) for row in W],[]))))
        truth.append((int(poss),int(proj)))
    result=subprocess.run([exe,'3'],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
    for i,(r,t) in enumerate(zip(result.stdout.splitlines(),truth,strict=True)):
        assert tuple(map(int,r.split()))==t,(lines[i],t,r)
    # Full size, known support. Actual bilingual excerpts with scrambled and shifted charts.
    # Check the occupied column sets directly at the supplied origins on the plants.
    src=sources()
    tests=[]
    for lang in ('EN','FI'):
        text,alpha,idx=src[lang]
        for q in range(5):
            loc=rng.sample(range(41),len(alpha)-q)
            chart=loc+[i+41 for i in loc[:q]]
            rng.shuffle(chart)
            starts=rng.sample(idx.tolist(),9)
            x=[[chart[alpha.index(ch)] for ch in text[i:i+64]] for i in starts]
            # In original coordinates, identity shift is feasible for every column.
            cols=[masks(c,41) for c in zip(*x)]
            tests.append(' '.join(map(str,[64,len(alpha),q]+sum(cols,[]))))
    result=subprocess.run([exe,'41'],input='\n'.join(tests)+'\n',text=True,capture_output=True,check=True)
    assert result.stdout.splitlines()==['1 1']*10,result.stdout
    # Forward feedback including a non-unit coefficient, arbitrary shared key and 41 offsets.
    Y=[]
    req=[]
    for trace in range(12):
        a,b=2*(trace+1),41
        letters=rng.sample(range(41),6)
        c=letters+[x+41 for x in letters[:3]]
        x=[[v]*64 for v in c]
        Y.append(plant(x,a,b,[rng.randrange(82) for _ in range(64)]))
        req.append((1681*trace+41*a,5))
    result=subprocess.run([exe,'64','500','10'],input=inputs(Y,req),text=True,capture_output=True,check=True)
    assert len(result.stdout.splitlines())==12
    for line in result.stdout.splitlines():
        status=int(line.split()[1])
        assert status&3==1 and (status>>4)&3==1
    return dict(paired=63**2*24,four=800,bilingual=10,with_digits=12)

def inputs(packets,req):
    return '\n'.join(' '.join([str(max(map(len,Y))),*(' '.join(map(str,row))
                  for row in itertools.zip_longest(*Y,fillvalue=-1))]) for Y in packets)+'\n'+''.join(
        f'{index} {mask}\n' for index,mask in req)

def run(which):
    start=limit()
    exe=TMP/('prefix'+which)
    info={'controls':controls(exe),'runs':[]}
    print(which,info['controls'],flush=True)
    data=eyes()
    info['order']=list(data)
    sequence=[1681*t+k for k in range(1681) for t in range(12)]
    statuses=[[3]*5 for _ in sequence]
    prior=0.0
    for horizon,steps in [(64,(500000,15000000)),(0,(5000000,))]:
        for it,nodes in enumerate(steps):
            req=[]
            for j in sequence:
                want=sum(1<<k for k,s in enumerate(statuses[j]) if s!=0 and not(k==1 and j%1681==0))
                if want: req.append((j,want))
            if not req:break
            left=1475-childtime()-time.process_time()-prior
            if left<0:break
            log=TMP/f'prefix{which}_{horizon}_{it}.log'
            if '--reuse-complete-C' in sys.argv and which=='C' and horizon==64 and it==0:
                rows=log.read_text().splitlines()
                assert [int(r.split()[0]) for r in rows]==sequence
                prior=float(rows[-1].split()[-1])
                info['reused_complete_log']=sha(log.read_bytes())
                returncode=0
            else:
                with log.open('w') as f:
                    p=subprocess.run([exe,str(horizon),str(nodes),str(left)],input=inputs(data.values(),req),
                                     text=True,stdout=f)
                assert p.returncode in (0,2)
                returncode=p.returncode
            records=log.read_text().splitlines()
            for row in records:
                idx,code,big,small,cpu=row.split()
                for k in range(5):
                    s=(int(code)>>(2*k))&3
                    if s!=3:statuses[int(idx)][k]=s
            stats=dict(horizon=horizon,nodes=nodes,asked=len(req),completed=len(records),large=int(big),
                       exact=int(small),cpu_cpp=float(cpu),rc=returncode,
                       status=dict(Counter(k for v in statuses for k in v)))
            print(stats,flush=True)
            info['runs'].append(stats)
            info['prefix' if horizon else 'with_fallback']=[''.join(str(c) for r in statuses[i*1681:(i+1)*1681] for c in r) for i in range(12)]
            info['child_cpu_s']=round(prior+childtime(),5)
            save('prefix'+which,info,start)

if __name__=='__main__': run(sys.argv[1])
