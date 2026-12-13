from test import *
import io

def draws(rep):
    mod=1<<64
    seed=int(hashlib.sha256(f'W618|rails|{rep}'.encode()).hexdigest(),16)
    a,b,c,d=[seed//mod**i%mod for i in (3,2,1,0)]
    while True:
        t=5*b%mod
        yield ((128*t)%mod+t//(1<<57))*9%mod
        y=d^b
        a,b,c,d=a^y,b^c^a,c^a^((b<<17)%mod),((y<<45)%mod)+(y>>19)

def partition(line,g):
    v=[c in V for c in line]
    size=sum(v)
    for i in reversed(range(1,len(v))):
        x=next(g)
        while x<(1<<64)%(i+1):x=next(g)
        j=x%(i+1)
        v[i],v[j]=v[j],v[i]
    left=[i for i,t in enumerate(v) if t]
    right=[i for i,t in enumerate(v) if not t]
    assert len(left)==size and sorted(left+right)==list(range(len(line)))
    return ''.join(line[i] for i in left),''.join(line[i] for i in right)

def run():
    t=time.monotonic()
    runs=books();_,qs=base.eyes()
    with (O/'scan.csv').open() as f: rows=list(csv.DictReader(f))
    for rep in [1,99]:
        g=draws(rep)
        packet=io.StringIO()
        for q in qs:print(len(q),*q,file=packet)
        for l in range(2):
            data=[[partition(line,g) for line in run] for run in runs[50*l:50*l+50]]
            for a in range(5):
                for run in data:
                    # Fifth slot is a filler for the fixed-shape pair replay.
                    s=''.join(pair[int(a>=2)]+pair[int(a<2)][::-1 if a%2 else 1] for pair in run)
                    vals=[]
                    for c in s:
                        x=ord(c)-65
                        vals.append(x+256 if vals and vals[-1]==x else x)
                    print(len(vals),*vals,file=packet)

        result=subprocess.check_output([B/'replay'],input=packet.getvalue(),text=True).splitlines();assert len(result)==90
        selected=[row for row in rows if int(row['rep'])==rep]
        assert len(selected)==72
        for i,row in enumerate(selected):
            r,s,*hist=map(int,result[i+9*(i//36)].split())
            k=max(j for j,v in enumerate(hist) if v)
            assert [sum(hist),hist[-1],k,hist[k],r,s]==list(map(int,list(row.values())[4:]))
        print(rep,time.monotonic()-t)
if __name__=='__main__':run()
