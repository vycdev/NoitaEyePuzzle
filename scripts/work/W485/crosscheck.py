"""Fresh computation of comparator masks, primary randomization and transfer inference."""
from evaluate import *
from seal import rank
from audit import full
from math import comb
from fractions import Fraction

def primary():
    books=[book(l) for l in ('EN','FI')]
    det=s.Detector(WORK)
    rebuilt=[]
    gains=defaultdict(list)
    columns=[[0.0]*1000 for _ in range(3)]
    for i,(r,text,w,t) in enumerate(packets()):
        master=r['master']
        c=circular(text,s.key(master+100000*t))
        rebuilt.append(rank(c,list(map(list,det(c))),master,r['arm']))
        assert rebuilt[-1]==r
        if not w: continue
        scores={}
        groups=defaultdict(list)
        good=set()
        d=set()
        p=set()
        for st,a,x,b,y,v,k,h in r['rows']:
            e=a,x,b,y
            groups[st].append(e)
            scores[e]=v
            if text[a][x]==text[b][y]: good.add(e)
            if k: d.add(e)
            if h: p.add(e)
        final=full(c,r['raw'])
        for key,g,base in [('full',groups,final),('global',{0:list(scores)},d)]:
            chosen,_=pick(g,scores,base,'plant',master)
            gains[key].append((len(chosen&good)-len(base&good))/len(base))
        n=0
        diff=[0]*1000
        gain=[0]*1000
        for st,edges in groups.items():
            rand=rng('null/plant/'+str(st),master)
            t=len(good.intersection(edges))
            f=len(edges)-t
            n+=t*f
            if not f or not t: continue
            all_edges=set(edges)
            freq=Counter(scores[e] for e in edges)
            for draw in range(1000):
                if not draw:
                    positives=all_edges&good
                elif t<=f:
                    positives=set(rand.sample(edges,t))
                else:
                    positives=all_edges-set(rand.sample(edges,f))
                neg=all_edges-positives
                pos=freq-Counter(scores[e] for e in neg)
                diff[draw]+=sum(pos[a]*(freq[b]-pos[b])*((a>b)-(a<b)) for a in freq for b in freq)
                gain[draw]+=len(neg&d)-len(neg&p)
        for h in range(1000):
            if n: columns[(master-BASE)%2][h]+=.5+diff[h]/(2*n)
            columns[2][h]+=gain[h]/len(d)
    tails=[sum(x>=a[0]-1e-12 for x in a)/len(a) for a in columns]
    assert tails==read(OUT/'primary.json')['summary']['null']['raw']
    assert sha256((json.dumps(rebuilt,separators=(',',':'))+'\n').encode()).hexdigest()==read(OUT/'seal.json')['rank']['sha256']
    return dict(raw=tails,comparators={k:[mean(v),sum(x>0 for x in v),sum(x<0 for x in v)]
                                      for k,v in gains.items()})

def transfer():
    from transfer import segments
    books=segments()
    report=read(OUT/'transfer.json')
    for shard in range(2):
        for master,t,kept,rows in read(WORK/f'transfer{shard}.json'):
            idx=master-BASE-70000
            base,_=s.tree_source(books[idx%4],s.derive(master,'source'),'P')
            text=s.project(base,s.FULL)
            def err(e): return int(text[e[0]][e[1]]!=text[e[2]][e[3]])
            groups=defaultdict(list)
            dep=Counter()
            flags=Counter()
            candidates=[]
            w=h=both=0
            for row in rows:
                a,b,d,sign=row[:4],row[4:8],row[8],row[9]
                for side,e in enumerate((a,b)):
                    k=(d,e[0],e[2],side)
                    groups[k].append(err(e))
                    dep[d]+=1
                    candidates.append((d,err(e)))
                    if (side==0 and sign<0) or (side==1 and sign>0):
                        flags[k]+=1
                        w+=err(e)
                        h+=err(b if side==0 else a)
                        both+=err(a)*err(b)
            q=sum(flags.values())
            weights={k:Fraction(flags[k],len(v)) for k,v in groups.items()}
            matched=sum(sum(v)*weights[k] for k,v in groups.items())
            shallow=0
            if q:
                cutoff=sorted(candidates)[q-1][0]
                remain=q-sum(d<cutoff for d,v in candidates)
                shallow=sum(v if d<cutoff else Fraction(v*remain,dep[d]) if d==cutoff else 0
                            for d,v in candidates)
            assert report['rows'][idx][:10]==[idx,len(kept),sum(map(err,kept)),len(rows),q,w,h,both,
                                               float(matched),float(shallow)]
    out={}
    for i,lang in enumerate(('EN','FI')):
        rows=report['rows'][i::2]
        weights=Counter(abs(r[5]-r[6]) for r in rows if r[5]!=r[6])
        target=sum(max(r[6]-r[5],0) for r in rows)
        dist={0:1}
        for v,n in weights.items():
            new=Counter()
            for h in range(n+1):
                for prior,k in dist.items():
                    if prior+v*h<=target: new[prior+v*h]+=k*comb(n,h)
            dist=new
        p=sum(dist.values())/(2**sum(weights.values()))
        rand=rng('transfer/'+lang,'boot')
        intervals=[[] for j in range(6)]
        for trial in range(1999):
            chosen=[rows[2*int(rand.random()*600)+j] for j in (0,1) for _ in range(600)]
            b,_,n,w,h,both,m,d=[sum(r[k] for r in chosen) for k in range(2,10)]
            for a,x in zip(intervals,(w/n,w/b,(w-both)/(w+h-2*both),(w-h)/n,(w-m)/n,(w-d)/n)):
                a.append(x)
        ci=[[sorted(v)[j] for j in (49,1949)] for v in intervals]
        t=report['summary'][lang]
        assert ci==t['intervals']
        out[lang]=dict(p=p,intervals=ci,criteria=[t['discordant']>=24,t['metrics'][2]>=.65,
                    t['holm']<=.05,t['metrics'][0]>=.03,t['metrics'][1]>=.03,
                    ci[4][0]>0 and ci[5][0]>0])
    return out

if __name__=='__main__':
    start=time.monotonic()
    report=dict(primary=primary(),transfer=transfer(),seconds=time.monotonic()-start)
    save(OUT/'crosscheck.json',report)
    print(report)
