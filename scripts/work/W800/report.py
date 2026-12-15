"""Aggregate the checked decisions. Counts and certificates only."""
from certificate import *
import replay as prior

def read(name):return json.loads((OUT/(name+'.json')).read_text())

def constants():
    data=read('constant')
    eye=data['packets'][-1]
    assert not any(eye['identity_bad'])
    records=eye['records']
    assert len(records)==180
    vals=from_csv()
    hist=Counter()
    for (cell,width),r in zip(it.product(CELLS,range(2,17)),records):
        hist[sum(1<<j for j,x in enumerate(r['spans']) if not any(x[1:]))]+=1
        stop,frame,inv=cell
        g=body(vals,frame)
        seq=[t-t%width for t in range(max(map(len,g)))]
        # Third implementation undoes by reverse swaps and checks per-pair
        # crossing counts with actual interval ends, including both sides.
        back=other_values(vals,cell)
        for k,(p,a,q,b,n) in enumerate(w.SPANS):
            def cuts(i,j):
                return sum(bit for c,bit in ((a,1),(b,2))
                           if any((v-frame)%width==0 for v in range(c+i+1,c+j+1)))
            def get(panel,c):return back[seq[c-frame]][panel][c]
            bins=[cuts(0,n-1)]+[0]*8
            for i,j in it.combinations(range(n),2):
                L=get(p,a+i)==get(p,a+j)
                R=get(q,b+i)==get(q,b+j)
                if L!=R:bins[1+4*R+cuts(i,j)]+=1
            assert bins==r['spans'][k]
    d=prior.subsets(hist)
    assert d['pass_all']==0
    by=[]
    for j in range(15):
        Sp=[x['spans'][j] for x in records]
        cnt=Counter(s[0] for s in Sp)
        by.append(dict(id=j+1,range=w.SPANS[j],cut=[cnt[k] for k in range(4)],
            fails=sum(any(x[1:]) for x in Sp),pairs=list(map(sum,zip(*Sp)))[1:]))
    return dict(subsets=d,bars_clean=sum(not d['bars'] for d in records),
                total_bars=sum(d['bars'] for d in records),cut_hist=Counter(r['cut'] for r in records),
                failed_hist=eye['failed_hist'],by_stretch=by)

def widths():
    fast=['events','forward']
    tab=[]
    for route in fast:
        run=read('widths_'+route)
        statuses=read('unit_'+route)
        tab.append([(x['tag'],[d['simple'] for d in x['cases']],[d['expanded'] for d in x['cases']],y['status'])
                    for x,y in zip(run['packets'],statuses)])
    out=[]
    for (tag,s,e,a),(tag2,s2,e2,b) in zip(*tab):
        assert (tag,s,e)==(tag2,s2,e2)
        assert None not in s and None not in e
        assert all(x==y or min(x,y)<0 for x,y in zip(a,b))
        out.append(dict(tag=tag,simple=s,expanded=e,unit=[min(x,y) for x,y in zip(a,b)]))
    return out

def broken():
    a,b=[read('breaks_'+r) for r in ['events','forward']]
    assert a['index']==b['index']
    out=[]
    for p,q in zip(a['packets'],b['packets']):
        assert p['tag']==q['tag']
        if 'alias' in p:
            assert p==q
            continue
        kinds=Counter()
        examples=[]
        for ids,(u,v),(x,y) in zip(a['index'],p['results'],q['results']):
            assert not ((u^x)&~(v|y))
            for label,i in ids:
                kinds[label]+=1
                if u&x:
                    kinds[label+'_pass']+=1
                    kinds[label+'_cells']+=bin(u&x).count('1')
                    pos=EDGES[i] if label=='pair' else (i,)
                    examples.append([label,[divmod(j,160) for j in pos],u&x])
                if v|y:kinds[label+'_unknown']+=1
        out.append(dict(tag=p['tag'],totals=kinds,passes=examples))
    return out

def report():
    c=constants()
    b=broken()
    ww=widths()
    count=load()
    first=read('calibration_forward')
    assert first['first32']==read('calibration_reverse')['first32']
    print(c['subsets']['smallest'],c['bars_clean'],c['total_bars'])
    print('conflict comparisons',list(map(sum,zip(*(r['pairs'] for r in c['by_stretch'])))))
    print('unit',Counter(u for t in ww[:8] for u in t['unit']))
    print('width min',[min(x for x in t['expanded'] if x) for t in ww])
    print('drop',[(e['tag'],e['totals']) for e in b])
    print('eye breaks',b[0]['passes'])
    print('timing',[(p['tag'],sum(x['cpu'] for x in p['cases'])) for p in read('reverse')['packets'][-1:]])
    print('counts',sum(x[1] for (tag,cell),x in count.items() if tag=='eyes'))
    dump('report.json',dict(constant=c,breaks=b,widths=ww))
if __name__=='__main__':report()
