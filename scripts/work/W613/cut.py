from threshold import *
def objective(E,x):
    return sum(x[a]==x[b]==x[c] for a,b,c in E)

def dual(E,n,target,d,penalty):
    scale=10**6
    M=[[penalty*scale if i!=j else d[i] for j in range(n)] for i in range(n)]
    const=2*len(E)+penalty*(n-n%2)
    for e in E:
        for i,j in itertools.combinations(e,2):
            if i==j: const+=2
            else:
                M[i][j]+=scale; M[j][i]+=scale
    assert (const-8*target)*scale>=sum(d)
    # Independent exact check of leading principal minors by Bareiss.
    prev=1
    for i in range(n):
        pivot=M[i][i]
        assert pivot>0
        for j in range(i+1,n):
            for k in range(i+1,j+1):
                M[j][k]=(pivot*M[j][k]-M[j][i]*M[k][i])//prev
        prev=pivot

def solve(E,n,seconds,penalty=0):
    data=f'{n} {len(E)} {seconds} {penalty}\n'+''.join('%d %d %d\n'%tuple(e) for e in E)
    p=subprocess.Popen([G/'cut'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    p.stdin.write(data);p.stdin.close()
    line=p.stdout.readline().split(); assert line[0]=='dual'
    target=int(line[1]); d=list(map(int,line[2:]))
    dual(E,n,target,d,penalty)
    initial=p.stdout.readline().split()
    if n==83: print('root',initial,flush=True)
    _,ok,inc,balanced,nodes,prunes,cpu,w,b=p.stdout.readline().split()
    assert p.wait()==0
    inc=int(inc); balanced=int(balanced)
    assert inc==objective(E,w)+penalty*((2*w.count('1')-n)**2-n%2)//8
    if balanced<10**8: assert abs(2*b.count('1')-n)<=1 and objective(E,b)==balanced
    assert target<inc
    return dict(complete=int(ok),upper=inc,balanced=balanced,nodes=int(nodes),prunes=int(prunes),cpu=float(cpu),root=target+1,diagonal=d,penalty=penalty),w,b

def main():
    key=sys.argv[1]; t=time.monotonic()
    if key=='tiny':
        for i in range(120):
            r=rng('cut',i); n=r.randrange(3,14)
            E=[tuple(r.choices(range(n),k=3)) for _ in range(r.randrange(1,5*n))]
            pen=8 if i%2 else 0
            rec,_,_=solve(E,n,1,pen)
            opt=min(objective(E,x)+pen*((2*x.count('1')-n)**2-n%2)//8 for x in itertools.product('01',repeat=n))
            assert rec['complete'] and rec['upper']==opt
        print('tiny pass',time.monotonic()-t)
        return
    P,S=read(); parts=split(P,S,key)
    pen=int(sys.argv[3]) if len(sys.argv)>3 else 0
    rec,w,b=solve(sum(clauses(parts),[]),83,int(sys.argv[2]),pen)
    for x,label in [(w,'upper'),(b,'balanced')]:
        if rec[label]==10**8: continue
        by=[sum(max(0,len(list(g))-2) for p in panel for _,g in itertools.groupby(x[i] for i in p)) for panel in parts]
        assert sum(by)+(pen*((2*x.count('1')-83)**2-1)//8)==rec[label]
        rec[label+'_runs']=by
    rec['seconds']=time.monotonic()-t
    print({k:v for k,v in rec.items() if k!='diagonal'},flush=True)
    (D/f'cut_{key}_{pen}.json').write_text(json.dumps(rec)+'\n')
if __name__=='__main__':main()
