"""Small exhaustive controls, support-only packet traversal, CPU/cap accounting."""
from collections import Counter
import itertools
import subprocess
from shared import *

def shifts(x):
    return [((x<<i)|(x>>(41-i)))&((1<<41)-1) for i in range(41)]

def direct(rows):
    # All placements including wraparound. First column pins the common origin.
    (a,b),(c,d),(e,f)=rows
    costs=set()
    for p,q in zip(shifts(c),shifts(d)):
        for u,v in zip(shifts(e),shifts(f)):
            costs.add(((a|p|u).bit_count(),(b|q|v).bit_count()))
    return costs

def controls(exe):
    io=[]
    expected=[]
    # Exhaust all supports made from three residue positions on a pair of clocks.
    # Demanding independent rotations (41^2) on three-clock controls follows.
    sub=[(p,q) for p in range(1,8) for q in range(8) if q&p==q]
    rng=random.Random(733)
    def test(rows,costs,A,cap):
        io.append(' '.join(map(str,[len(rows),A,cap]+[v for pair in rows for v in pair])))
        expected.append([int(any(b<=A for b,d in costs)),int(any(d<=cap and b+d<=A for b,d in costs))])
    for u,v in itertools.product(sub,repeat=2):
        costs={((u[0]|a).bit_count(),(u[1]|b).bit_count()) for a,b in zip(shifts(v[0]),shifts(v[1]))}
        for A in range(1,7):
            for cap in range(4): test([u,v],costs,A,cap)
    for _ in range(256):
        c=[]
        for i in range(3):
            n=rng.randrange(1,10)
            loc=rng.sample(range(41),n)
            r=rng.randrange(min(4,n,9-n)+1)
            c.append((sum(1<<j for j in loc),sum(1<<j for j in loc[:r])))
        costs=direct(c)
        for cap in range(9):
            low=min((b+d for b,d in costs if d<=cap),default=28)
            for A in (max(1,low-1),low): test(c,costs,A,cap)
    for q in (0,1,2,3,4):
        # Planted full-size packets, each template translated by a fresh amount.
        # All have one common containing chart, including the forced double set.
        seq=[]
        letters=rng.sample(range(41),9-q)
        for t in range(136):
            off=rng.randrange(41)
            cnt=min(9,136-t)
            row=letters[:max(1,min(9-q,cnt))]
            doubles=letters[:max(0,cnt-len(row))]
            seq.append(tuple(sum(1<<((u+off)%41) for u in vals) for vals in (row,doubles)))
        test(seq,{(9-q,q)},9,q)
    output=subprocess.run([exe],input='\n'.join(io)+'\n',text=True,check=True,capture_output=True)
    for i,line in enumerate(output.stdout.splitlines()):
        assert list(map(int,line.split()))==expected[i],(i,io[i],line,expected[i])
    assert len(output.stdout.splitlines())==len(expected)
    # Test the actual rank -> masks route with supplied synthetic x and running digits.
    # 41-lift, both original halves of the chart, 9-way ragged packet.
    packets=[]
    lines=[]
    for i in range(12):
        n1,n2=rng.randrange(41),rng.randrange(41)
        if not (n1 or n2): n1=1
        lift=i%4
        a=n1+41*(lift//2)
        b=n2+41*(lift%2)
        d=i%5
        single=rng.sample(range(41),9-d)
        x=single+[u+41 for u in single[:d]]
        rows=[[x[j]]*(136-abs(4-j)*5) for j in range(9)]
        packets.append(plant(rows,a,b,[rng.randrange(82) for _ in range(136)]))
        lines.append((i*1681+n1*41+n2,1<<(1+lift)))
    out=subprocess.run([exe,'9','5','5000','5'],input=inputs(packets,lines),text=True,check=True,capture_output=True)
    assert len(out.stdout.splitlines())==12
    for i,row in enumerate(out.stdout.splitlines()):
        assert (int(row.split()[1])>>(2*(1+i%4)))&3==1
    return dict(two_clocks=len(sub)**2*24,three_clocks=256*9*2,full_support=5,packet_plants=12)

def inputs(packets,requests):
    return '\n'.join(' '.join(map(str,[len(row),*row])) for Y in packets for row in Y)+'\n'+''.join(
        f'{index} {mask}\n' for index,mask in requests)

def childtime():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime

def batch(which,exe,packets,A,split,nodes,req,stage):
    left=1475-childtime()-time.process_time()
    if left<=0 or not req:return {},{}
    log=TMP/f'projection{which}_{A}_{stage}.log'
    with log.open('w') as f:
        proc=subprocess.run([exe,str(A),str(split),str(nodes),str(left)],input=inputs(packets,req),text=True,stdout=f)
    assert proc.returncode in (0,2)
    rows=log.read_text().splitlines()
    out={}
    for line in rows:
        index,code,high,low,cpu=line.split()
        out[int(index)]=[(int(code)>>(2*k))&3 for k in range(5)]
    stats=dict(threshold=A,split=split,nodes=nodes,asked=len(req),completed=len(out),large_nodes=int(high),
                small_nodes=int(low),cpp_cpu=float(cpu),rc=proc.returncode,
                status=dict(Counter(k for v in out.values() for k in v)))
    print(which,stage,stats,flush=True)
    return out,stats

def writeinfo(which,info,start):
    info['child_cpu_s']=round(childtime(),5)
    save('projection'+which,info,start)

def analyze(which):
    start=limit()
    exe=TMP/('project'+which)
    info={'controls':controls(exe),'runs':[]}
    print(which,info['controls'],flush=True)
    y=eyes()
    info['order']=list(y)
    packets=list(y.values())
    for A,split in [(27,5),(30,6 if which=='A' else 7)]:
        statuses=[[3]*5 for _ in range(1681*12)]
        def store():
            info[str(A)]=[''.join(str(c) for r in statuses[i*1681:(i+1)*1681] for c in r) for i in range(12)]
            writeinfo(which,info,start)
        # Interleave the traces to distribute any CPU-limited prefix.
        sequence=[1681*t+k for k in range(1681) for t in range(12)]
        for stage,nodes in enumerate([50000,1500000,50000000]):
            requests=[]
            for j in sequence:
                want=sum(1<<k for k,s in enumerate(statuses[j]) if s>=2 and not(k==1 and j%1681==0))
                if want: requests.append((j,want))
            if not requests:break
            runs,stats=batch(which,exe,packets,A,split,nodes,requests,stage)
            if not stats: break
            info['runs'].append(stats)
            for j,row in runs.items():
                for k,s in enumerate(row):
                    if s!=3:statuses[j][k]=s
            store()
            if stats['rc']:break
        store()

if __name__=='__main__':analyze(sys.argv[1])
