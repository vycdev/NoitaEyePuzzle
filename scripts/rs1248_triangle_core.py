"""Explain the unresponsive copy14 pilot and target retained-core edits."""
from rs1248_triangle import DSU, load_function
from rs1248_common import *
def run():
    clock('stage5_core_price_before')
    old=read(R/'TRIANGLE.json');ct=eye();sk=read(ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json')
    windows=[dict(id=w['clause'],i=w['i'],s=w['start'],j=w['j'],t=w['other_start'],n=w['length']) for w in sk['windows']]
    offsets=np.cumsum([0]+L).tolist()
    def pos(b,t):return offsets[b]+t
    def pairs(w):return [(pos(w['i'],w['s']+k),pos(w['j'],w['t']+k)) for k in range(w['n'])]
    def graph(drop=None):
        d=DSU(sum(L))
        for i,j,n in TREE:
            for t in range(n):d.union(pos(i,t),pos(j,t))
        for t in range(49):
            if ct[0][t]==ct[1][t]:d.union(pos(0,t),pos(1,t))
        for w in windows:
            if w['id']!=drop:
                for p,q in pairs(w):d.union(p,q)
        return d
    def rank(d):return sum(L)-len({d.find(x) for x in range(sum(L))})
    full=graph();assert rank(full)==378;price=[]
    for item in old['designs']:
        w=item['window'];d=graph(w['id']);base_rank=rank(d)
        lost=[k for k,(p,q) in enumerate(pairs(w)) if d.find(p)!=d.find(q)]
        core=[k for k in lost if 4<=k<w['n']-4]
        for k in range(4,w['n']-4):d.union(*pairs(w)[k])
        price.append(dict(premise=w['id'],whole_window_rank_lost=378-base_rank,lost_offsets=lost,
             core_lost_offsets=core,core_independent_ties=rank(d)-base_rank,core_implied_by_other17=not core))
    assert [x['premise'] for x in price if not x['core_implied_by_other17']]==[10]
    dump('TRIANGLE_CORE_PRICE',dict(prices=price,
       conclusion='Keeping the other17 S3 copies/openings/mask implies all retained-core equalities for8 and14. Only10 can be independently relaxed among these three. The3 released raw equalities for14 are offsets0,1,2, outside margin4, explaining its identically zero chart-collision response. This is a conditional source-graph theorem, not an assertion that all other17 are true on the Eye.',
       focused_plan='100 original paired C0nd source/key draws, no redraw. New different-letter edit plans constrained to kept-source components that can break retained core10 (offsets4..10); exactly1/2 physical edits. Earlier full-window edit results remain preserved separately.'))
    ns=dict(N=N,DSU=DSU,collections=collections,itertools=itertools,math=math,POLICIES={'core1071':dict(margin=4,min_length=24,conflict='longest')})
    load_function('scripts/ef1247_measure.py',{'extract'},ns);load_function('scripts/ef1247_closure.py',{'closure'},ns)
    tri=[w for w in windows if w['id'] in (8,10,14)];w=next(w for w in tri if w['id']==10)
    d=graph(10);groups=collections.defaultdict(list)
    for x in range(sum(L)):groups[d.find(x)].append(x)
    corepairs=[pairs(w)[k] for k in range(4,w['n']-4)]
    roots={d.find(x) for p,q in corepairs if d.find(p)!=d.find(q) for x in (p,q)}
    comp=[groups[x] for x in sorted(roots)];one=[x for x in comp if len(x)==1];two=[x for x in comp if len(x)==2]
    rows=[]
    for i in range(100):
        lang='en' if i%2==0 else 'fi';raw,_=source(lang,1248500000+i);flat=sum(raw,[])
        baseline=[flat[full.find(x)] for x in range(sum(L))];deck,us=key('C0nd',1248600000+i)
        for count in (1,2):
            options=one if count==1 else two+[a+b for a,b in itertools.combinations(one,2)]
            assert options
            rng=random.Random(1248800000+100*i+count)
            for attempt in range(1000):
                chosen=rng.choice(options);mut=baseline[:];cs=collections.defaultdict(list)
                for x in chosen:cs[d.find(x)].append(x)
                for indices in cs.values():
                    oldv=baseline[indices[0]];v=rng.randrange(A-1);v+=v>=oldv
                    for x in indices:mut[x]=v
                if any(mut[p]!=mut[q] for p,q in corepairs):break
            else:raise RuntimeError('CORE_EDIT_NOT_REALIZED')
            assert sum(a!=b for a,b in zip(mut,baseline))==count
            for ww in windows:
                if ww['id']!=10:assert all(mut[p]==mut[q] for p,q in pairs(ww))
            text=[mut[offsets[b]:offsets[b+1]] for b in range(9)];out=encode(text,deck,us)
            if i in (0,1,98,99):assert out==physical(text,deck,us)
            maps,_=ns['extract'](out,tri,'core1071');coll=ns['closure'](maps)['row_collisions']
            rows.append(dict(index=i,lang=lang,edits=count,collisions=coll,changed_positions=chosen))
    write(G/'triangle_core_rows.json',rows);summary=[]
    for count in (1,2):
        vals=[r['collisions'] for r in rows if r['edits']==count]
        summary.append(dict(edits=count,n=len(vals),with_collision=sum(x>0 for x in vals),at_least_eye=sum(x>=30 for x in vals),central95=np.quantile(vals,[.025,.975],method='inverted_cdf').tolist()))
    dump('TRIANGLE_CORE_CONTROLS',dict(rows=summary,encoded_packets=200,scope='Paired original100 known-key source draws, newly targeted edit plans. Descriptive controls, no new Eye fit or inferred plaintext letters.'))
    clock('stage5_core_price_complete',encoded_packets=200)
if __name__=='__main__':run()
