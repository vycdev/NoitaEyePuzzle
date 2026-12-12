"""Audit mirror contrasts and quantify both sides of selection without oracle filtering."""
from common import *
from fractions import Fraction
from itertools import combinations
from math import comb,lcm

def exact_tail(vals):
    # Positive contributions may be exchanged for negative in each nonzero packet.
    # Count subsets whose total magnitude is at most the observed loss mass.
    weights=Counter(abs(x) for x in vals if x)
    target=sum((-x for x in vals if x<0),Fraction(0))
    scale=lcm(*[w.denominator for w in weights])
    def count(upper):
        unit=scale if scale<=100000 else 10000
        def grid(x,up):
            p=x*unit
            return -(-p.numerator//p.denominator) if up else p.numerator//p.denominator
        bound=grid(target,upper)
        dist={0:1}
        for q,n in sorted(weights.items(),key=lambda z:-z[1]):
            step=grid(q,not upper)
            new=Counter()
            for h in range(n+1):
                c=comb(n,h)
                for k,v in dist.items():
                    pos=k+h*step
                    if pos<=bound: new[pos]+=v*c
            dist=new
        return sum(dist.values())
    low=count(False)
    high=low if scale<=100000 else count(True)
    total=2**sum(weights.values())
    return dict(nonzero=sum(weights.values()),scale=scale,num=[low,high],den=total,p=[low/total,high/total])

def secondary(raw):
    candidates=defaultdict(list)
    graphs=[defaultdict(list),defaultdict(list)]
    for h,(i,x,j,y,n) in enumerate(raw):
        for d in range(4,n-4):
            a=(i,x+d)
            b=(j,y+d)
            dep=min(d,n-1-d)-4
            candidates[a+b].append((n,dep,-h))
            for ix in range(1+int(dep>=4)):
                graphs[ix][a].append(b)
                graphs[ix][b].append(a)
    results=[]
    for g in graphs:
        proof=defaultdict(set)
        for t,nbs in g.items():
            for a,b in combinations(sorted(set(nbs)),2):
                if a+b in candidates: proof[a+b].add(t[0])
        results.append({e:len(proof[e]) for e in candidates})
    mirrored=[]
    used=set()
    for h,(i,x,j,y,n) in enumerate(raw):
        for offset in range(4,n//2):
            a,b=offset,n-1-offset
            e=(i,x+a,j,y+a)
            f=(i,x+b,j,y+b)
            if all(max(candidates[z])[-1]==-h for z in [e,f]):
                assert not used.intersection([e,f])
                used.update([e,f])
                mirrored.append((e,f,a-4))
    return results,mirrored

def consistent(c,edges):
    seen={}
    for i,x,j,y in edges:
        a,b=c[i][x],c[j][y]
        for k,v in [(0,a),(1,b)]:
            if (a,b)!=seen.setdefault((i,j,y-x,k,v),(a,b)): return False
    return True

def arm_stats(scores,pairs,bad,kept,stats):
    stats['edges']+=len(scores)
    stats['errors']+=len(bad)
    stats['retained_errors']+=len(kept&bad)
    new=set(kept)
    n=delta=variable=0
    for a,b,d in pairs:
        stats['paired']+=1
        n+=int((a in bad)!=(b in bad))
        if scores[a]==scores[b]: continue
        lo,hi=(a,b) if scores[a]<scores[b] else (b,a)
        weak,strong=int(lo in bad),int(hi in bad)
        variable+=int(weak!=strong)
        delta+=weak-strong
        stage=('both' if hi in kept else 'swap') if lo in kept else (
            'direct' if hi in kept else 'neither')
        if stage=='swap':
            new.remove(lo)
            new.add(hi)
        group='early' if a[2]<=2 else ('late' if {a[0],a[2]}<={4,6,7,8} else 'other')
        for label in ('all','left' if lo==a else 'right',group,'near' if d<4 else 'deep',stage):
            stats[label+'/n']+=1
            stats[label+'/weak']+=weak
            stats[label+'/strong']+=strong
            stats[label+'/both_false']+=weak*strong
    assert len(new)==len(kept)
    return n,delta,variable,new

def main():
    start=time.monotonic()
    path=WORK/'rep.json'
    assert sha256(path.read_bytes()).hexdigest()==read(OUT/'rep_seal.json')['rank']['sha256']
    archive=read(OUT/'rep.json')
    books=[book(l) for l in ('EN','FI')]
    stats=defaultdict(Counter)
    signs=defaultdict(list)
    for i,rec in enumerate(read(path)):
        master=rec['master']
        book_i=books[i%2]
        text=s.project(s.tree_source(book_i,s.derive(master,'source'),'P')[0],s.FULL)
        results,pairs=secondary(rec['raw'])
        bad={(a,x,b,y) for a,x,b,y in results[0] if text[a][x]!=text[b][y]}
        kept={tuple(r[1:5]) for r in rec['rows'] if r[6]}
        lang=['EN','FI'][i%2]
        for j,scores in enumerate(results):
            assert scores=={tuple(r[1:5]):r[[5,8][j]] for r in rec['rows']}
            label=lang+'/'+['original','interior'][j]
            t=stats[label]
            n,v,q,changed=arm_stats(scores,pairs,bad,kept,t)
            assert [n,v,q]==archive['rows'][i][4+j][-3:]
            if n: signs[label].append(Fraction(v,n))
            if changed!=kept:
                c=s.twins(book_i,master)[2][0][0]
                assert consistent(c,kept)
                t['change_packets']+=1
                valid=consistent(c,changed)
                t['valid']+=int(valid)
                if valid: t['valid_net']+=len(kept&bad)-len(changed&bad)
    for label,v in signs.items():
        lang,score=label.split('/')
        reference=archive['summary'][lang][score]['auc']['mirror']
        assert len(v)==reference[0] and abs(reference[1]-.5-mean(v)/2)<1e-14
    tails={k:exact_tail(v) for k,v in signs.items()}
    save(OUT/'mirror.json',dict(tails=tails,counts=stats,seconds=time.monotonic()-start))
    print(tails)
    for k,t in stats.items():
        print(k,{h:v for h,v in t.items() if h.startswith(('all/','both/','swap/')) or '/' not in h})
if __name__=='__main__': main()
