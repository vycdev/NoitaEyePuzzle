"""Periodic packets with independently chosen panel motifs and shared key."""
from draws import *
from collections import defaultdict, Counter
import itertools,time,hashlib
ALL=(1<<83)-1
lengths=tuple(n-1 for n in LENGTHS)
def dist(phase,n):
    return (phase&1)*((n+1)//2)+(phase>>1)*(n//2)
def mask(code):
    w=[66]
    for t,x in enumerate([code[0]]+list(code[1:])*48,1):
        w.append(audit.CHART[w[-1]][(x+17*t)%82])
    return sum(1<<x for x in set(w))
def options(n):
    groups=defaultdict(list)
    for k,p in enumerate(running.PAIRS):
        for x in range(n):
            for y in range(n):
                groups[bytes(running.mix([x,y,x],p))].append((k,x,y))
    bank=defaultdict(list)
    for code,g in groups.items():
        if len(g)<2:continue
        support=mask(code)
        for (i,x,y),(j,u,v) in itertools.combinations(g,2):
            assert i<j
            phase=int(x!=u)+2*int(y!=v)
            bank[i,j].append((support,phase,x,y,u,v))
    return bank

def dominate(opts):
    # On a single panel the phase order 0 < even <= odd < both is universal.
    def score(p):return [0,2,1,3][p]
    ordered=sorted(opts,key=lambda x:(score(x[1]),bin(x[0]).count('1')),reverse=True)
    keep=[]
    for o in ordered:
        if all(o[0]&s[0]!=o[0] for s in keep):keep.append(o)
    return keep

def maximize(opts):
    if not opts:return -1,[],0
    best=opts[0]
    table={0:(0,[])}
    nodes=0
    for i,n in enumerate(lengths):
        nxt={}
        for m,(value,path) in table.items():
            for o in ([best] if m==ALL else opts):
                nodes+=1
                if nodes>2_000_000:return None,[],nodes
                u=m|o[0]
                v=value+dist(o[1],n)
                if u not in nxt or v>nxt[u][0]:nxt[u]=(v,path+[o])
        table=nxt
    return (*table.get(ALL,(-1,[])),nodes)

def independent(opts):
    # Branch on the rarest missing rank. Repetition only matters as padding.
    # For a fixed multiset of phase types, smaller letters-only costs (even
    # positions) go on shorter panels, with a choice at odd panel lengths.
    if not opts:return -1,0
    richest=max((o[1] for o in opts),key=lambda p:dist(p,99))
    perfect=sum(dist(richest,n) for n in lengths)
    def score(phases):
        # Extend by best available type and solve the assignment by subset DP.
        phases=tuple(sorted(phases+(richest,)*(9-len(phases))))
        if phases in memo:return memo[phases]
        values={0:0}
        for p in phases:
            new={}
            for m,s in values.items():
                for j,n in enumerate(lengths):
                    if m>>j&1:continue
                    k=m|1<<j
                    new[k]=max(new.get(k,-1),s+dist(p,n))
            values=new
        memo[phases]=values[511]
        return values[511]
    memo={tuple([richest]*9):perfect}
    byrank=[[o for o in opts if o[0]>>j&1] for j in range(83)]
    rare=sorted(range(83),key=lambda j:len(byrank[j]))
    if not byrank[rare[0]]:return -1,0
    best=-1
    pending=[(0,())]
    seen=set()
    while pending and best<perfect:
        m,phases=pending.pop()
        if (m,phases) in seen:continue
        seen.add((m,phases))
        if len(seen)>2_000_000:return None,len(seen)
        val=score(phases)
        if val<=best:continue
        if m==ALL:
            best=val
            continue
        if len(phases)==9:continue
        j=next(j for j in rare if not m>>j&1)
        for o in byrank[j]:
            pending.append((m|o[0],tuple(sorted(phases+(o[1],)))))
    return best,len(seen)

def verify(i,j,value,path,sha):
    def make(q):return [[0]+([o[q],o[q+1]]*68)[:n] for n,o in zip(lengths,path)]
    a,b=make(2),make(4)
    assert hamming(a,b)==value
    w=emit(a,(*running.PAIRS[i],0))
    packet_shape(w)
    assert w==emit(b,(*running.PAIRS[j],0))
    for k,rows in [(i,a),(j,b)]:
        key=(*running.PAIRS[k],0)
        assert audit.invert(w,key)==rows and audit.forward(rows,key)==w
    sha.update(bytes(sum(w,[])))

def main():
    start=time.process_time()
    report={}
    for n in [26,29]:
        bank=options(n)
        for mode in ['constant','alternating','either']:
            stats=Counter()
            results=[]
            sha=hashlib.sha256()
            peak=[0,0]
            for i,j in itertools.combinations(range(64),2):
                use=bank[i,j]
                if mode!='either':
                    c=mode=='constant'
                    use=[o for o in use if (o[2]==o[3])==c and (o[4]==o[5])==c]
                raw=max((sum(dist(o[1],s) for s in lengths) for o in use),default=-1)
                val,path,nodes=maximize(dominate(use))
                check,visited=independent(use)
                peak=[max(peak[0],nodes),max(peak[1],visited)]
                if check is None or val is None:val=None
                else:
                    assert check==val
                    if val>=0:verify(i,j,val,path,sha)
                stats[str(raw)+','+str(val)]+=1
                results.append(val)
            print(n,mode,stats,peak,time.process_time()-start,flush=True)
            report[str(n)+mode]=dict(hist=stats,maxima=results,peak=peak,sha256=sha.hexdigest())
    write(OUT/'multi.json',dict(data=report,cpu=time.process_time()-start))
if __name__=='__main__':main()
