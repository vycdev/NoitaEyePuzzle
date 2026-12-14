"""One panel per space code suffices for a negative. Allow private slope pairs."""
from common import *
import switch as sw

dll=ct.CDLL(str(GEN/'single.dylib'))
dll.single.argtypes=[I,I,I,B8,B8,B8,B8,I,I,B8,B8,I,I,I32,ct.c_double]
budget=450.


def classify(rows,fs,keys,indices,base,limit,bound=37):
    global budget
    h,m=fs[0].shape
    assert len(keys)==base or (limit==2 and len(set(indices[base:]))==1 and
                                len(set(keys[base:,0]))==1)
    y=arr([list(row)+[0]*(h-len(row)) for row in rows])
    lengths=arr(list(map(len,rows)))
    out=np.empty((m,5),'i4')
    maps=arr(fs)
    inv=arr(np.argsort(maps,axis=-1))
    t=time.process_time()
    status=dll.single(m,h,len(rows),lengths,y,maps,inv,len(keys),base,keys,
                      arr(indices),bound,2000000,out,budget)
    budget-=time.process_time()-t
    if status==1:
        raise TimeoutError("joint CPU budget reached")
    assert status==0,status
    return out


def tiny():
    counts=Counter()
    for m,h in [(3,5),(4,4),(5,3)]:
        rr=rng(f'tiny-one/{m}')
        fs=arr([[rr.sample(range(m),m) for _ in range(h)] for _ in range(2)])
        keys=arr([[rr.randrange(m) for _ in range(h)] for _ in range(2)]
                 + [[i*j%m for j in range(h)] for i in range(m)])
        idx=[0,1]+[0]*m
        for base,limit in [(2,2),(len(idx),0)]:
            for a in range(2,m+1):
                # Exhaustive plaintext and scatter, with full choice at every word.
                legal=defaultdict(set)
                for x in permutations(range(m),a):
                    def extend(t,used,out):
                        if t==h:
                            legal[out].add(x[-1])
                            return
                        def letters(u,i,slopes,seq):
                            for c in range(a):
                                v=(x[c]+int(keys[i,u-t]))%m
                                nxt=seq+(int(fs[idx[i],t,v]),)
                                if c==a-1 or u+1==h:
                                    extend(u+1,slopes,nxt)
                                else:
                                    letters(u+1,i,slopes,nxt)
                        for i in range(len(idx)):
                            slopes=used|{i} if i>=base else used
                            if len(slopes)<=limit:
                                letters(t,i,slopes,out)
                    extend(0,set(),())
                for seq in product(range(m),repeat=h):
                    actual=classify([seq],fs,keys,idx,base,limit,a)
                    assert not actual[:,3].any()
                    assert set(np.flatnonzero(actual[:,0]<0))==legal[seq]
                    counts['yes']+=len(legal[seq])
                    counts['no']+=m-len(legal[seq])
    return dict(counts)


def plants(mask):
    rr=rng('single')
    count=0
    for lang,book in enumerate(books()):
        for mode in 'KD':
            for stop,o in mask:
                opts=sw.options(mode,mask,stop,o,keybank())
                fs,keys,idx,base,limit=opts
                x=dict(zip(K.ALPHA[lang],rr.sample(range(82),len(K.ALPHA[lang]))))
                a=rr.randrange(len(book)-120)
                t='  TEST A '+book[a:a+100]+' Z'
                choices=[0,len(keys)-1,3,len(keys)-2]
                b=w=0
                row=[]
                for u,c in enumerate(t):
                    i=choices[w%4]
                    row.append(int(fs[idx[i]][b,(x[c]+int(keys[i,u-b]))%82]))
                    if c==' ': b=u+1;w+=1
                val=classify([row],*opts,len(x))
                assert val[x[' '],0]==-1 and val[x[' '],3]==0
                count+=1
    return count


def campaign(mode,mask,wires,decks):
    score=Counter()
    certs=Counter()
    absent={}
    for label,deck,frame,rows,_ in packets(wires,decks,mask):
        stop,_,o=label.split('/')
        if rows is None or (mode=='K' and o=='I'):
            continue
        x=classify(rows,*sw.options(mode,mask,stop,o,keybank()))
        score['total']+=len(x)
        score['proved']+=int((x[:,0]>=0).sum())
        score['calls']+=int(x[:,4].sum())
        score['capped_attempts']+=int(x[:,3].sum())
        score['A']+=int(x[:,1].sum())
        score['B']+=int(x[:,2].sum())
        for p in x[:,0]:
            if p>=0:
                certs[K.PANELS[p]]+=1
        if (x[:,0]<0).any():
            absent[label]=dict(unproved=int((x[:,0]<0).sum()),
                               with_cap=int(((x[:,0]<0)&(x[:,3]>0)).sum()))
    return dict(score=score,by_panel=certs,absent=absent)


if __name__=='__main__':
    w,d=init()
    mask=masks()
    t0=time.process_time()
    if sys.argv[1]=='controls':
        res=dict(tiny=tiny(),plants=plants(mask))
        res['cpu']=time.process_time()-t0
        print(res)
        save('single_controls.json',res)
        sys.exit()
    assert (OUT/'single_controls.json').exists()
    for mode in sys.argv[1:]:
        assert mode in ('K','D')
        cases={}
        for tag,wires,decks in list(nulls(w,d))[:16]+[('eyes',w,d)]:
            try:
                cases[tag]=campaign(mode,mask,wires,decks)
            except TimeoutError as e:
                print(mode,tag,'UNKNOWN from this packet onward',e)
                sys.exit()
            print(tag,mode,cases[tag]['score'],450-budget,flush=True)
            save('single_'+mode+'.json',dict(cases=cases,cpu=450-budget,total=time.process_time()-t0))
