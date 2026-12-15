"""One remaining hard null. Split the least two local domains into disjoint subproblems."""
from digits import *

def main():
    before=time.monotonic()
    P=subprocess.Popen([GEN/'branches','pairs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    alt=Digits()
    records=[]
    cpu=0
    tasks=json.loads((OUT/'tie_breaks.json').read_text())['rows']
    packets={(n,k):(v,w) for n,k,v,w in alltraces()}
    for n,k,label,prior in tasks:
        if prior[-1][0]!='cap':continue
        ev,full=packets[n,k];b=books()[label]
        d=[]
        for g in range(83):
            sub=[v for v in ev if v[0]==g]
            valid=[a for a in range(82) if direct(sub,b,[a]*83)]
            d.append((len(valid),g,valid))
        (_,g,G),(_,h,H)=sorted(d)[:2]
        prefix=f'82 83 {1+max(t for c,y,t in ev)} {len(ev)} 1 0.045\n'+' '.join(map(str,form(b)))+'\n'
        src=prefix+''.join('%d %d %d\n'%v for v in ev)
        statuses=Counter()
        for u,v in product(G,H):
            pin=[-1]*83;pin[g]=u;pin[h]=v
            P.stdin.write(src+' '.join(map(str,pin))+'\n');P.stdin.flush()
            q=P.stdout.readline().split()
            cpu+=float(q[4])
            statuses[q[0]]+=1
            if q[0]=='yes':
                a=list(map(int,q[5:]))
                check(ev,b,a);check(full,b,a)
                assert alt.trial(ev,b,truth=a,which=(1,))[0][0]=='yes'
                break
            if cpu>30:break
        records.append([n,k,label,g,len(G),h,len(H),statuses])
    P.stdin.close();assert P.wait()==0
    alt.close()
    print(records,cpu,flush=True)
    save('branches.json',dict(rows=records,cpu=[cpu,alt.cpu[1]],elapsed=time.monotonic()-before))
if __name__=='__main__':main()
