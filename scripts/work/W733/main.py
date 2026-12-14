"""Run A then B. Compare all first failures and every word-start join including duplicates."""
from collections import Counter
from shared import *
import forward
import recur

def hist(arr):
    return dict(sorted(Counter(int(n) for n in arr).items()))

def traces(data):
    return {tag:dict(lengths=list(map(len,Y)),record=sha(json.dumps(Y).encode()),
                     packet_difference=sha(bytes((y-Y[4][t])%82 for row in Y for t,y in enumerate(row))),
                     pair_difference=sha(bytes((y-z)%82 for y,z in zip(Y[0],Y[6]))))
            for tag,Y in data.items()}

def main(which):
    start=limit()
    assert which in ('A','B')
    engine=recur if which=='A' else forward
    assert (OUT/'controls.json').exists()
    data=eyes()
    src=sources()
    info=dict(inputs=files(),traces=traces(data),letters=LAWS,
              books={tag:dict(characters=len(text),sha256=sha(text.encode()),
                         starts=len(idx),prefixes=len({text[i:i+20] for i in idx.tolist()}),
                         words64=len({text[i:i+64] for i in idx.tolist()}),
                         alphabets={k:keyed(alpha,k) for k in KEYS})
                     for tag,(text,alpha,idx) in src.items()})
    fails={}
    cells={}
    for tag,Y in data.items():
        t0=time.process_time()
        F=engine.test(Y,COEF,LAWS)
        fails[tag]=F
        for num,law in enumerate(LAWS):
            p,q=F[:,:,num].T
            L=min(len(Y[0]),len(Y[6]))
            cells[tag+'-'+law]=dict(nine_first=hist(p),pair_first=hist(q),
                nine_full=int((p==len(Y[4])).sum()),pair_full=int((q==L).sum()),
                pair_tiers=[int((q>=n).sum()) for n in TIERS],
                failure_sha=sha(F[:,:,num].tobytes()))
        print(which,tag,round(time.process_time()-t0,3),
              [int(v) for v in (F[:,1,:]>=20).sum(axis=0)],flush=True)
    time1=time.process_time()
    info.update(cells=cells)
    hits={}
    joins=0
    pairs_tested=0
    for num,(law,X) in enumerate(LAWS.items()):
        bank=src[law[:2]]
        for k,key in enumerate(KEYS):
            x=encode(bank,law,key)
            index=engine.Index(x)
            for tag,Y in data.items():
                F=fails[tag]
                for i in np.flatnonzero(F[:,1,num]>=20):
                    a,b=COEF[i]
                    pairs=index.join(Y,a,b)
                    joins+=1
                    pairs_tested+=len(x)**2
                    if not pairs[0]: continue
                    report=[]
                    for n,tier in zip(TIERS,pairs):
                        tuples=[]
                        for u,v in tier:
                            ok=engine.pinned(Y,X,a,b,x[u],x[v],n)
                            full=ok and F[i,0,num]==len(Y[4])
                            tuples.append([int(bank[2][u]),int(bank[2][v]),bool(ok),bool(full)])
                        report.append(dict(n=n,pairs=len(tier),packet=sum(w[2] for w in tuples),
                                           entire=sum(w[3] for w in tuples),
                                           first=tuples[:3],digest=sha(json.dumps(tuples).encode())))
                    hits[f'{tag}-{law}-{key}-{a}-{b}']=report
        print(which,law,joins,len(hits),flush=True)
    info.update(joins=joins,offset_pairs_by_multiplicity=pairs_tested,hits=hits)
    if which=='B':
        other=json.loads((OUT/'A.json').read_text())
        assert json.loads(json.dumps(info))=={k:other[k] for k in info}
    info['cpu_until_joins']=round(time1,5)
    save(which,info,start)

if __name__=='__main__':
    main(sys.argv[1])
