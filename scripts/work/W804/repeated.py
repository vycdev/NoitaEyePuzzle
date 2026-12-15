"""Full-coverage positive controls with deliberately frequent meetings."""
import model as M
from model import L,IDS,B,rng,Counter
from decision import process,decide
from practice import plant
from time import process_time,monotonic


def build(cid,mode):
    c,_,_,reset,H,k=plant(cid,mode,'repeat')
    random=rng('meet',cid,mode)
    def choices(g,t):
        deck=[a for a in c.B if a!=g]
        row=reset if t==0 else (H[g]+k[t])%30
        return {deck[c.Q[row][col]]:j for j,col in enumerate(c.C)}
    lengths=[n+1-c.frame for n in M.lengths]
    start=choices(c.first_prev(),0)
    for anchor in random.sample(list(start),len(start)):
        # Emit anchor at t=0 for one group, then alternate.
        options=[]
        for t in range(max(lengths)):
            allowed=start if t==0 else choices(anchor,t)
            pair=[a for a in allowed if a!=anchor and anchor in choices(a,t+1)]
            if not pair:
                break
            random.shuffle(pair)
            options.append(pair)
        if len(options)==max(lengths):
            break
    assert len(options)==max(lengths)
    js,wires=[],[]
    for p,n in enumerate(lengths):
        w=[B.C0[p],66,5][:c.frame]
        seq=[]
        for t in range(n):
            g=w[-1] if t or c.frame==3 else c.first_prev()
            a=anchor if t%2==p%2 else options[t][(p//2)%len(options[t])]
            seq.append(choices(g,t)[a])
            w.append(a)
        js.append(seq)
        wires.append(w)
    return c,wires,js,reset,H,k


def evaluate(proc,c,w,truth=None):
    ys,ev=M.I.traces(c,w)
    if truth:
        js,r,H,k=truth
        M.replay(c,w,ys,r,H,k,js)
    stats,R,edges,rev=M.check(c,w,ys)
    if not R or stats['empty']:
        assert truth is None
        return None
    status,sol=decide(proc,30,edges,rev,(5,10))
    if sol is not None:
        M.replay_free(c,w,ys,min(R),sol)
    if truth:
        assert sol is not None
    return dict(**stats,**status)


def run():
    t,w=process_time(),monotonic()
    report=[]
    with process() as proc:
        for cid in IDS:
            for mode in ('literal','supplied','free'):
                c,wires,js,r,H,k=build(cid,mode)
                original=evaluate(proc,c,wires,(js,r,H,k))
                if mode!='free':
                    assert original['S']=='yes'
                # Try an output outside the original row on the shortest panel.
                j=len(wires[0])-1
                prev=wires[0][j-1]
                row=(H[prev]+k[j-c.frame])%30
                deck=[a for a in c.B if a!=prev]
                change=None
                for rank in range(82):
                    if c.D[row][rank]>=0:
                        continue
                    altered=[wires[0][:-1]+[deck[rank]]]+wires[1:]
                    change=evaluate(proc,c,altered)
                    if change:
                        break
                report.append(dict(cid=cid,mode=mode,positive=original,change=change))
    print(Counter(r['positive']['F'] for r in report),
          Counter(r['change']['F'] if r['change'] else 'local' for r in report))
    M.save('repeated',dict(cases=report,python=process_time()-t,wall=monotonic()-w))


if __name__=='__main__':
    M.prepare()
    run()
