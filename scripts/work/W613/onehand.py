from threshold import *
def one(p,E,n,sec,k=0,rev=0):
    p.stdin.write(f'{n} {len(E)} {k} {sec} {rev}\n'+''.join('%d %d %d\n'%tuple(e) for e in E));p.stdin.flush()
    ok,best,count,inter,nodes,cpu=p.stdout.readline().split()
    return dict(ok=int(ok),best=int(best),count=int(count),minimum_overlap=int(inter),nodes=int(nodes),cpu=float(cpu))
def main():
    p=subprocess.Popen([G/'onehand'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    f=sys.argv[1]
    if f=='tiny':
        for i in range(160):
            r=rng('hand',i);n=r.randrange(3,13)
            E=[tuple(r.choices(range(n),k=3)) for _ in range(r.randrange(1,3*n))]
            good=[set(x) for k in range(n+1) for x in itertools.combinations(range(n),k) if not any(set(e)<=set(x) for e in E)]
            k=len(good[-1])
            for rev in (0,1):
                rec=one(p,E,n,2,0,rev)
                assert rec['ok'] and rec['best']==k
                assert rec['count']==sum(len(x)==k and k>0 for x in good)
        print('tiny pass')
        return
    P,S=read();E=sum(clauses(split(P,S,f)),[])
    sec,k,rev=map(int,sys.argv[2:])
    if rev==2:
        # Independent order within frequency strata.
        perm=rng('order',0).sample(range(83),83)
        E=[tuple(perm[v] for v in e) for e in E]
    out=one(p,E,83,sec,k,rev==1 and 1 or 0)
    print(f,k,rev,out,flush=True)
    (D/f'hand_{f}_{k}_{rev}.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
