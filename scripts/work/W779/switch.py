"""Wordwise menus K, M and D. No chart is fitted or returned."""
from common import *

dll=ct.CDLL(str(GEN/'switch.dylib'))
dll.change.argtypes=[I,I,I,I,B8,B8,B8,I,I,I,B8,B8,I,I,I32]
dll.change.restype=None


def solve(rows,fs,keys,indices,base,limit,bound=37):
    m=fs[0].shape[1]
    h=fs[0].shape[0]
    assert keys.shape==(len(indices),h)
    y=arr([list(row)+[0]*(h-len(row)) for row in rows])
    assert y.max()<m
    lengths=arr(list(map(len,rows)))
    out=np.empty((2,m,2),'i4')
    cpu=[]
    for method in (0,1):
        maps=arr(fs) if method else arr(np.argsort(fs,axis=-1))
        t=time.process_time()
        dll.change(method,m,h,len(rows),lengths,y,maps,len(keys),base,limit,keys,
                   arr(indices),bound,2000000,out[method])
        cpu.append(time.process_time()-t)
    a,b=out[:,:,0]
    assert ((a==b)|(a<0)|(b<0)).all()
    return out,np.array(cpu)


def tiny():
    counts=Counter()
    for m,h,n2 in [(3,3,2),(4,3,1)]:
        rr=rng(f'tiny-switch/{m}')
        fs=arr([[rr.sample(range(m),m) for _ in range(h)] for _ in range(2)])
        keys=arr([[rr.randrange(m) for _ in range(h)] for _ in range(4)])
        idx=[0,1,1,0]
        for base,limit in [(1,2),(4,0)]:
            for a in range(2,m+1):
                legal=defaultdict(set)
                for x in permutations(range(m),a):
                    def emit(n):
                        words=set()
                        for text in product(range(a),repeat=n):
                            for choices in product(range(4),repeat=1+text[:-1].count(a-1)):
                                b=u=0
                                out=[]
                                for t,c in enumerate(text):
                                    i=choices[u]
                                    v=(x[c]+int(keys[i,t-b]))%m
                                    out.append(int(fs[idx[i],b,v]))
                                    if c==a-1:
                                        u+=1
                                        b=t+1
                                words.add((tuple(out),frozenset(i for i in choices if i>=base)))
                        return words
                    for p,q in product(emit(h),emit(n2)):
                        if len(p[1]|q[1])<=limit:
                            legal[p[0]+q[0]].add(x[-1])
                for seq in product(range(m),repeat=h+n2):
                    got,_=solve([seq[:h],seq[h:]],fs,keys,idx,base,limit,a)
                    assert set(np.flatnonzero(got[0,:,0]))==legal[seq]
                    counts['pass']+=len(legal[seq])
                    counts['fail']+=m-len(legal[seq])
    return dict(counts)


def options(name,mask,stop,o,bank,k=0):
    if name=='K':
        return ([mask[stop,v][0] for v in 'WI'],arr(list(bank[:8])*2),[0]*8+[1]*8,16,0)
    if name=='M':
        return ([mask[v][0] for v in mask],arr([bank[k]]*6),list(range(6)),6,0)
    return ([mask[stop,o][0]],bank,[0]*90,8,2)


def plants(mask):
    rr=rng('switch')
    bank=keybank()
    n=0
    for lang,book in enumerate(books()):
        for name in 'KMD':
            for trial in range(12):
                opts=options(name,mask,list(STOPS)[trial%3],'WI'[trial%2],bank,rr.randrange(90))
                fs,keys,idx,base,limit=opts
                x=dict(zip(K.ALPHA[lang],rr.sample(range(82),len(K.ALPHA[lang]))))
                choices=list(range(base))+rr.sample(range(base,len(keys)),limit)
                rows=[]
                for p in range(9):
                    a=rr.randrange(len(book)-130)
                    text='  '+book[a:a+100+p]+' END'
                    b=0
                    row=[]
                    track=[]
                    for t,c in enumerate(text):
                        if t==b:
                            i=choices[-1] if t==0 else choices[-2] if t==1 else rr.choice(choices)
                        track.append(i)
                        y=fs[idx[i]][b,(x[c]+int(keys[i,t-b]))%82]
                        row.append(int(y))
                        if c==' ':
                            b=t+1
                    anchor=0
                    for t,v in enumerate(row):
                        opt=track[anchor]
                        r=(fs[idx[opt]][anchor].tolist().index(v)-int(keys[opt,t-anchor]))%82
                        assert r==x[text[t]]
                        if r==x[' ']: anchor=t+1
                    rows.append(row)
                result,_=solve(rows,*opts,len(x))
                assert (result[:,x[' '],0]==1).all(),(name,lang,trial,result[:,x[' ']])
                n+=1
    return n


def run(name,mask,bank,wires,decks):
    score=Counter()
    spent=np.zeros(2)
    high=np.zeros(2,dtype=int)
    nodes=np.zeros(2,dtype=np.int64)
    history={}
    seen=set()
    for label,deck,frame,rows,_ in packets(wires,decks,mask):
        stop,_,o=label.split('/')
        if name=='M':
            alias=(tuple(deck),frame)
            if alias in seen:
                continue
            seen.add(alias)
        if name=='K' and o=='I':
            continue
        if rows is None:
            score['top']+=1
            continue
        # A handles E3 first, B handles W3 first.
        ys=[rows[4]]+rows[:4]+rows[6:]+[rows[5]]
        totals=Counter()
        for k in range(90 if name=='M' else 1):
            opts=options(name,mask,stop,o,bank,k)
            x,elapsed=solve(ys,*opts)
            spent+=elapsed
            high=np.maximum(high,x[:,:,1].max(axis=1))
            nodes+=x[:,:,1].sum(axis=1)
            decisions=x[:,:,0].min(axis=0)
            totals.update({'yes':int((decisions==1).sum()),'no':int((decisions==0).sum()),
                           'caps':int((decisions<0).sum())})
        score.update(totals)
        history[label]=dict(totals)
    return dict(counts=dict(score),cpu=spent.tolist(),max_nodes=high.tolist(),nodes=nodes.tolist()),history


if __name__=='__main__':
    t0=time.process_time()
    w,d=init()
    mask=masks()
    bank=keybank()
    if sys.argv[1]=='controls':
        tests=dict(tiny=tiny(),plants=plants(mask))
        tests['cpu']=time.process_time()-t0
        save('switch_controls.json',tests)
        print(tests)
        sys.exit()
    assert (OUT/'switch_controls.json').exists()
    for name in sys.argv[1:]:
        assert name in 'KMD'
        elapsed=np.zeros(2)
        cases={}
        for tag,wires,decks in list(nulls(w,d))[:16]+[('eyes',w,d)]:
            v,hist=run(name,mask,bank,wires,decks)
            cases[tag]=v
            elapsed+=v['cpu']
            print(tag,name,v['counts'],elapsed,flush=True)
            assert max(elapsed)<900
        save('switch_'+name+'.json',dict(cases=cases,target=hist,cpu=elapsed.tolist()))
