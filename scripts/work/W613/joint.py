from threshold import *
def construct(p,x):
    states={'':''}
    for v in p:
        states={(s+u)[-2:]:prefix+u for s,prefix in states.items()
                for u in ('AB' if x[v]=='?' else x[v]) if s!=u*2}
        if not states:return None
    t=next(iter(states.values()))
    assert not ('AAA' in t or 'BBB' in t)
    assert all(x[v]=='?' or x[v]==u for v,u in zip(p,t))
    return t

def joint(proc,P,n,goal,sec,rev):
    proc.stdin.write(f'{n} {len(P)} {goal} {sec} {rev}\n'+''.join(str(len(p))+' '+' '.join(map(str,p))+'\n' for p in P))
    proc.stdin.flush()
    ok,k,nodes,tested,bnodes,dp,cpu,x=proc.stdout.readline().split()
    if int(k)>=goal:
        assert n-x.count('?')==int(k)
        assert all(construct(p,x) is not None for p in P)
    return dict(complete=int(ok),threshold=goal,limit=int(k),nodes=int(nodes),tested=int(tested),
                bnodes=int(bnodes),dp=int(dp),cpu=float(cpu),sizes=[x.count('A'),x.count('B')])

def main():
    engine='jointfast' if '--packed' in sys.argv else 'joint'
    proc=subprocess.Popen([G/engine],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    f=sys.argv[1]
    if f=='tiny':
        for i in range(160):
            r=rng('joint',i);n=r.randrange(3,8)
            P=[[r.randrange(n) for _ in range(r.randrange(4,14))] for j in range(3)]
            k=max(n-x.count('?') for x in itertools.product('AB?',repeat=n) if all(construct(p,x) for p in P))
            for rev in (0,1):
                rec=joint(proc,P,n,1,1,rev)
                assert rec['complete'] and rec['limit']==k,(P,k,rec)
        print('tiny pass')
        return
    P,S=read();parts=sum(split(P,S,f),[])
    goal,sec,rev=map(int,sys.argv[2:5])
    out=joint(proc,parts,83,goal,sec,rev)
    print(f,rev,out,flush=True)
    (D/f'{engine}_{f}_{goal}_{rev}.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
