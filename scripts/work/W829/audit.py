"""Read only named W829 results. Account for caps, retries, controls and route agreement."""
from base import *
sys.path.insert(0,str(HERE))
import parity
import exception
import stops

routes=('pairs','powers')
def read(name):
    return json.loads((OUT/(name+'.json')).read_text())

def literal():
    start=time.process_time()
    d=read('literal')
    assert all(v['complete']==0 and sum(v['hist'].values())==648*9 for v in d['rows'])
    assert d['books']==books()
    ws,decks=M.inputs()
    first=d['rows'][0]['first']
    assert len({tuple(row[:4]) for row in first})==len(first)==648
    hist=Counter()
    for i,f,streamname,label,row in first:
        # Absolute call numbers. Work with the surviving card index in the
        # original deck, and place all equal spellings at their cyclic distances.
        B=decks[L.NAMED[i][0]]
        word=books()[label]
        places={c:[j for j,z in enumerate(word) if z==c] for c in set(word)}
        offset=(9,82,83)[i]
        def state(j):return (234899046*pow(16807,j+offset,2147483647))%2147483647
        order=list(range(83))
        for j in range(1,83):
            b=83-j
            i2=(2*state(j)*b+2147483647)//4294967294
            order[b],order[i2]=order[i2],order[b]
        assert [order.index(x)%82 for x in range(83)]==d['turns'][i]
        assert len(row)==9
        for w,fail in zip(ws,row):
            g=B[0] if f==1 else w[2]
            for t,x in enumerate(w[f:]):
                y=B.index(x)-(B.index(x)>B.index(g))
                a=order.index(g)%82
                pool=sorted((j-a)%82 for j in places[word[(a+y)%82]])
                m=len(pool)
                q=(state(83+t)-(streamname=='s-1'))%m
                slot=pool[q]+(pool[q]>=B.index(g))
                if B[slot]!=x:
                    assert [t,g,x,y,m,pool.index(y),q]==fail
                    hist[str(t)]+=1
                    break
                g=x
            else:raise AssertionError
    assert dict(hist)==d['rows'][0]['hist']
    return [time.process_time()-start+d['rows'][0]['cpu'],sum(v['cpu'] for v in d['rows'][1:])]

def check_controls():
    cpu=[0.,0.]
    for name in ('controls','parity_controls','parity_fast_controls','exception_controls'):
        d=read(name)
        assert len(d['rows'])==48
        assert all(pin[0]==attempts[-1][0]=='yes' for r in d['rows'] for pin,attempts in r[-1])
        for i in (0,1):cpu[i]+=d['cpu'][i]
    factors=read('factors')
    assert len(factors['rows'])==48
    assert all(before[0]=='yes' and after[0]=='no' for row in factors['rows'] for before,after in row[-1])
    for i in (0,1):cpu[i]+=factors['cpu'][i]
    assert all(v[0]==1 for row in read('ordered_controls')['rows'] for v in row[-1])
    forks=read('forks')['rows']
    assert len(forks)==24
    for arm,lang,k,median,le4,censored,hist in forks:
        assert sum(hist.values())==2000 and hist['41']==censored
        assert sum(v for i,v in hist.items() if int(i)<=4)==le4
    return cpu

def aggregate(rows):
    return {kind:dict(Counter(v for k,v in rows.items() if k[0][0]==kind)) for kind in sorted({k[0][0] for k in rows})}

def check(mode,part,extras):
    names=['eye'] if part=='eyes' else [tag+str(i) for tag in 'ld' for i in range(8)]
    menus=[]
    for label in patterns():
        word=books()[label]
        if mode=='parity':suffixes=[(x,) for x,m in enumerate(parity.conventions(word))]
        elif mode=='exception':
            if '/cycle/' in label:continue
            suffixes=[(x,) for x,m in exception.options(word)]
        else:suffixes=[()]
        for suffix in suffixes:menus.append((label,)+suffix)
    expect=set()
    decks=list(stops.schedule().values())
    for name in names:
        for deck in (range(1,len(decks)-1) if mode=='stops' else ('D9','D')):
            for item in menus:expect.add((name,deck)+item)
    costs=[];runs=[];counts=[];timing=[]
    for route in routes:
        prefix=(mode+'_' if mode else '')+route+'_'+part
        votes={};cpu=elapsed=0.
        for suffix in ['']+extras.get(route,[]):
            d=read(prefix+suffix)
            assert d['route']==route and d['part']==part
            cpu+=d['cpu']+d['parent'];elapsed+=d['elapsed']
            def add(key,code):
                assert key in expect and votes.get(key,'cap')=='cap'
                assert code in ('no','cap','yes')
                votes[key]=code
            if mode=='stops':
                assert d['aliases']==decks and d['books']==list(patterns())
                for name,barred,grid in d['rows']:
                    assert len(grid)==len(d['books'])
                    for book,chars in zip(d['books'],grid):
                        assert len(chars)==len(decks)-2
                        for j,c in enumerate(chars,1):
                            if c!='.':add((name,j,book),['no','yes','cap'][int(c)])
            else:
                for row in d['rows']:add(tuple(row[:-1]),row[-1][0])
        assert set(votes)==expect
        costs.append(cpu);timing.append(elapsed);runs.append(votes);counts.append(aggregate(votes))
    joint={}
    for k in expect:
        a,b=[r[k] for r in runs]
        assert {a,b}!={'yes','no'}
        joint[k]=a if a==b else 'cap'
    result=dict(cost=costs,elapsed=timing,counts=counts,checked=aggregate(joint))
    if mode=='parity':result['ordinary']=aggregate({k:v for k,v in joint.items() if k[-1]==0})
    if mode=='exception':result['by_class']={j:aggregate({k:v for k,v in joint.items() if
            ('EN' if k[2].startswith('EN') else str(k[3]))==j}) for j in ('EN','4','6','10')}
    return result


def sensitivity(part):
    totals=[];times=[];paired=[]
    for route in routes:
        costs=elapsed=0.
        rejected=set()
        suffixes=[''] if route=='pairs' and part=='eyes' else ['','_retry']
        visits=defaultdict(set)
        for suffix in suffixes:
            d=read(f'edit_{route}_{part}'+suffix)
            costs+=d['cpu']+d['parent'];elapsed+=d['elapsed']
            assert d['books']==list(patterns())
            for name,deck,height,level in d['rows']:
                assert height==134
                for lo,hi,codes in level:
                    assert 0<=lo<hi<height and len(codes)==43
                    for i,c in enumerate(codes):
                        assert c in '.02'
                        if c=='.':continue
                        key=(name,deck,i)
                        visits[key].update(range(lo,hi))
                        if c=='0':rejected.update((name,deck,i,t) for t in range(lo,hi))
        assert len(visits)==(86 if part=='eyes' else 1376)
        assert all(v==set(range(133)) for v in visits.values())
        paired.append(rejected);totals.append(costs);times.append(elapsed)
    joint=paired[0]&paired[1]
    if part=='eyes':assert len(joint)==86*133
    return dict(cost=totals,elapsed=times,counts=[len(s) for s in paired],
                checked=Counter(k[0][0] for k in joint))

def english():
    _,ws,D=next(packets())
    hits={}
    for deck,B in D.items():
        ys=sorted({[x for x in B if x!=47].index(w[21]) for w in ws if w[20]==47})
        hits[deck]=ys
        assert ys[1]-ys[0]==2 and ys[1]<27 and ys[-2:]==[80,81]
        for col in range(27):
            b=list(range(27))*3+[col]
            for a in range(82):
                v=b[a:]+b[:a]
                left={v[:y].count(v[y]) for y in ys[:2] if v[y]!=col}
                if not left:
                    assert v[ys[0]]==v[ys[1]]==col
                    assert v[:ys[0]].count(col)!=v[:ys[1]].count(col)
                    continue
                assert left=={0}
                if v[80]==v[81]==col:assert v[:80].count(col)!=v[:81].count(col)
                else:assert {v[:y].count(v[y]) for y in ys[-2:] if v[y]!=col}=={2}
    return hits

def main():
    report={'english':english()}
    cpu=literal()
    controls=check_controls()
    proof=read('proof')['rows']
    assert len(proof)==read('check')['trees']==86
    assert sum(len(v) for deck,label,v in proof)==read('check')['nodes']
    assert sum(v.count(-1) for deck,label,v in proof)==read('check')['leaves']
    print('control searches',controls)
    for part in ('eyes','null'):
        eye=part=='eyes'
        total=[cpu[0 if eye else 1]]*2
        for mode in ('','parity','exception','stops'):
            if mode=='':
                extra={} if eye else {r:['_5.0'] for r in routes}
            elif mode=='parity':
                extra={r:['_2.0'] for r in routes} if eye else {'powers':['_0.075']}
            elif mode=='exception':
                extra={'pairs':['_6.0','_45.0'],'powers':['_8.0','_90.0']} if eye else {}
            else:
                extra={'powers':['_1.0']} if eye else {'pairs':['_0.125'],'powers':['_0.125','_1.0']}
            result=check(mode,part,extra)
            print(part,mode,result)
            report[(mode or 'main')+'_'+part]=result
            for i,c in enumerate(result['cost']):total[i]+=c
        cy=[]
        for i in (0,1):
            d=read('cycles_'+str(i)+'_'+part)
            assert [v['done'] for v in d['rows']]==[27,math.comb(30,8)]
            assert all(x==[0,0,0,-1] for v in d['rows'] for x in v['results'].values())
            cy.append([v['results'] for v in d['rows']])
            total[i]+=sum(v['cpu'] for v in d['rows'])
        assert cy[0]==cy[1]
        cols=read('columns')['rows']
        assert len(cols)==34 and all(min(map(int,r[3]))>=9 for r in cols)
        for i in range(2):total[i]+=sum(r[-1] for r in cols if (r[0]=='eye')==eye)
        result=sensitivity(part)
        print(part,'edit',result)
        report['edit_'+part]=result
        for i in range(2):
            total[i]+=result['cost'][i]
            if eye:
                total[i]+=read('proof')['cpu']+read('check')['cpu']
        print(part,total)
        report['cpu_'+part]=total
        assert max(total)<(1500 if eye else 600)
    save('audit',report)
if __name__=='__main__':main()
