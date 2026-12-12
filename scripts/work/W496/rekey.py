"""Hold words fixed while varying clocks' physical action through key draws."""
from transfer import t,OUT,ORDER,intervals,make,kills,Random,np,perf_counter
from replay import evaluate,packet
from curve import reps
from study import union,combinations
import sys
SOURCES=list(range(48200,48212))+list(range(49600,49612))


def evidence(src,rows):
    pairs=[(i,j) for i,j in combinations(sorted(reps()),2) if src[i]==src[j]]
    a,b=np.array(pairs).T
    masks=np.packbits(rows[:,a]!=rows[:,b],axis=0)
    return {p:int.from_bytes(bits,'big') for p,bits in zip(pairs,masks.T)}


def train(m):
    used=set()
    out=[]
    total=0
    for _ in range(6):
        x=max((p for p in m if p not in used),key=lambda p:(total|m[p]).bit_count())
        total|=m[x]
        used.add(x)
        out.append(x)
    return out


def run(test):
    start=perf_counter()
    freeze=OUT/'rekey_train.json'
    if test:
        trained=t.load(freeze)
    ans=t.load(OUT/'answers.json')['records']
    rng=Random(4977)
    nulls=np.zeros(999,int)
    records=[]
    for i,source in enumerate(SOURCES):
        p,key=packet(source-48200)
        _,src,old=evaluate(p,key,True)
        blocks=[]
        for j in range(32):
            kid=500000+100*i+j+32*int(test)
            _,check,rows=make(i,source,kid,True)
            assert np.array_equal(src,check)
            blocks.append(rows)
        rows=np.concatenate(blocks)
        m=evidence(src,rows)
        record=dict(rune=p['rune'],D=len(rows))
        if not test:
            choices=dict(simulated=train(m),original=train(evidence(src,old)),
                         optimal=ans[i]['equal']['pairs'],
                         span=[sorted([g[0],g[-1]]) for g in intervals(src)[:6]])
            record['choices']=choices
        else:
            assert trained['records'][i]['rune']==p['rune']
            choices=trained['records'][i]['choices']
            menu=list(m)
            for k in range(999):
                nulls[k]+=union(m[e] for e in rng.sample(menu,6)).bit_count()
        record['sizes']=[len(block) for block in blocks]
        record['baseline']=[kills(src,block,ORDER[:12]) for block in blocks]
        for name,pairs in choices.items():
            value=union(m[tuple(e)] for e in pairs).bit_count()
            a,b=np.array(pairs).T
            assert np.array_equal(src[a],src[b])
            hits=[int((block[:,a]!=block[:,b]).any(axis=1).sum()) for block in blocks]
            assert sum(hits)==value
            record[name]=hits
        records.append(record)
        print(p['rune'],len(rows),sum(record['simulated']),sum(record['span']),flush=True)
    data=dict(records=records,seconds=perf_counter()-start)
    if test:
        data.update(nulls=nulls.tolist(),freeze=t.digest(freeze))
    t.save(OUT/'rekey_test.json' if test else freeze,data)


if __name__=='__main__':
    run(sys.argv[1]=='test')
