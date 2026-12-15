"""Reader-local omissions. Direct slot supports checked by card sets on the live deck."""
from common import D,LOG,LENS,load_eyes,packets,stream,swapped,moves,save
from time import process_time

def make(log):
    pos,trans,ends=moves(log)
    allowed={name:[{0} for r in D] for name in ('slot','start','end','union')}
    for k,(i,j) in enumerate(log):
        before=swapped(range(83),log[:k],0)
        if i==j:
            continue
        after=swapped(range(83),log[k+1:],0)
        pair=[{i,j},{before[i],before[j]},{after.index(i),after.index(j)}]
        check=[{i,j},{r for r in D if pos[i][r]!=pos[0][r]},
               {r for r in D if trans[i][r]!=trans[0][r]}]
        assert pair==check
        for name,group in zip(('slot','start','end'),pair):
            for r in group:
                allowed[name][r].add(i)
                allowed['union'][r].add(i)
    return allowed,pos,trans,ends

def track(d,rows,opts,model,expected=None):
    _,pos,trans,ends=model
    decks=[[1<<g for g in d] for row in rows]
    history=[[] for row in rows]
    forced=set()
    other=[]
    best=0
    kinks={}
    checked=0
    for t in range(max(map(len,rows))):
        for h,row in enumerate(rows):
            if t>=len(row):
                continue
            g=row[t]
            sites={d.index(g)}
            for step in history[h]:
                sites={z for r in sites for z in step[r]}
            state=decks[h]
            assert sites=={r for r,v in enumerate(state) if v&(1<<g)}
            if expected is not None:
                assert expected[h][t] in sites
            if len(sites)==1:
                forced.update(sites)
            else:
                other.append(sites)
            checked+=1
            choices=set.union(*(opts[r] for r in sites))
            history[h].append([{pos[k][r] for k in choices} for r in range(83)])
            # Independent deck update. Every alternative takes the same full
            # move and then interchanges the two transported endpoints.
            full=[state[r] for r in trans[0]]
            nxt=full.copy()
            for r in range(83):
                if state[r]&(1<<g):
                    for k in opts[r]:
                        if ends[k]:
                            x,y=ends[k]
                            nxt[x]|=full[y]
                            nxt[y]|=full[x]
            decks[h]=nxt
        used=forced.copy()
        lower=len(used)
        for s in other:
            if not used.intersection(s):
                used.update(s)
                lower+=1
        best=max(lower,best)
        for limit in [27,30,37]:
            if best>limit: kinks.setdefault(limit,t)
        if best>37: break
    if expected is not None:
        assert best<=len(set().union(*map(set,expected)))
    return dict(bound=best,first=kinks,single=len(forced),queries=checked)

def control(rev,label,log,model):
    rng=stream(f'touch{rev}{label}')
    opts=model[0][label]
    sites=rng.sample(range(83),30)
    expected=[]
    rows=[]
    switches=0
    last={}
    for n in LENS:
        deck=D[:]
        actual=[]
        row=[]
        for t in range(n):
            r=rng.choice(sites)
            k=rng.choice(sorted(opts[r]))
            switches+=r in last and k!=last[r]
            last[r]=k
            row.append(deck[r])
            actual.append(r)
            deck=swapped(deck,log,k)
        expected.append(actual)
        rows.append(row)
    assert switches>0
    result=track(D,rows,opts,model,expected)
    assert result['queries']==1027
    return switches

if __name__=='__main__':
    t=process_time()
    models=[make(LOG),make(LOG[::-1])]
    out={'controls':{},'packets':{}}
    for rev,log in enumerate([LOG,LOG[::-1]]):
        for label in models[rev][0]:
            out['controls'][str(rev)+label]=control(rev,label,log,models[rev])
    for name,d,w in packets(load_eyes()[0]):
        out['packets'][name]={}
        for f in (1,3):
            for rev,model in enumerate(models):
                packet=[row[f:] for row in w]
                results={}
                for label in ('union','slot','start','end'):
                    results[label]=track(d,packet,model[0][label],model)
                    if label=='union' and results[label]['bound']>37:
                        break
                out['packets'][name][f'{f}/{rev}']=results
                print(name,f,rev,[(k,v['bound'])for k,v in results.items()],flush=True)
                assert process_time()-t<1500
    out['cpu']=process_time()-t
    save('touch.json',out)
