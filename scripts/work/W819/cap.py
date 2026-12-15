"""Diagnose accidental repeats and test distributing credit across pairs."""
from short import *
from operator import itemgetter
INDEX=[[PAIRS.index(pair) for pair in subset] for subset in ALL]
SELECT=[itemgetter(*indices) for indices in INDEX]

def components(rows):
    w=ct.create_string_buffer(36)
    best=H.short_score(b''.join(rows),SIZES,ALTS,w,50)
    return best,w.raw

def capped(rows):
    if rows is None:return -1
    total,values=components(rows)
    weights=[min(4,w) for w in values]
    state=[0]*512
    for m,choices in STEPS:
        state[m]=max(weights[i]+state[other] for i,other in choices)
    best=max(state[511^(1<<i)] for i in range(9))
    assert best==max(sum(get(weights)) for get in SELECT) and best<=total
    return best

def longest(tx,p,q,d):
    seq=[tx[p][a]==tx[q][a+d] for a in range(max(49,49-d),min(L[p],L[q]-d))]
    return max(map(len,bytes(seq).split(bytes([0]))))

def cases():
    found=[]
    for lang,law in C.CELLS:
        vals=json.loads((OUT/('short-'+lang+'-'+law+'.json')).read_text())
        for i,row in enumerate(vals):
            if max(row[-1])<13:continue
            t=row[0]
            r,tx,key,size=from_key(lang,law,i,'W819-short')
            alt=[]
            for seq in tx:
                v=seq[49:]
                r.shuffle(v)
                alt.append(seq[:49]+v)
            stats=[]
            for k,source in enumerate((tx,alt)):
                z=C.encode(law,key,source,True)
                g=convert(z,D,BASE,MENU[t])
                u=[convert(g,D,BASE,s,True) for s in MENU]
                values=[score(x) for x in u]
                if k==0:assert values==row[-1]
                win=values.index(max(values))
                best,w=components(u[win])
                chosen=max(INDEX,key=lambda ids:sum(w[j] for j in ids))
                assert best==sum(w[j] for j in chosen)
                contrib=[]
                for j in chosen:
                    p,q=PAIRS[j]
                    v,a,b=max((rep(u[win],p,a,q,b),a,b)
                        for a in range(50,L[p]-32) for b in range(50,L[q]-32) if a!=b)
                    assert v==w[j]
                    peak=max(longest(source,p,q,d) for d in range(50-L[p],L[q]-49) if d)
                    local=longest(source,p,q,b-a)
                    assert local<=peak
                    contrib.append([v,local,peak,p,a,q,b])
                stats.append([values,win,max(capped(x) for x in u),sorted(contrib,reverse=True)])
            found.append([lang,law,i,t,stats])
    return found

def run_cap():
    t=time.perf_counter()
    old=cases()
    save('selected.json',old)
    print('cases',len(old),time.perf_counter()-t,flush=True)
    meta={}
    for lang,law in C.CELLS:
        vals=[trial(lang,law,i,'W819-cap',capped) for i in range(1000)]
        name=lang+'-'+law
        save('cap-'+name+'.json',vals)
        meta[name]=summarize_short(vals)
        print(name,meta[name],time.perf_counter()-t,flush=True)
    wire=[bytes(x[1:]) for x in I.E]
    obs=[capped(convert(wire,D,BASE,s,True)) for s in MENU]
    meta['eye']=dict(printed=capped(wire),settings=obs)
    for tag in ('head','stream'):
        hist=Counter()
        for i in range(1999):
            r=rng('cap',tag,i)
            d,state=(bytes(r.sample(D[:74],74))+D[74:],BASE) if tag=='head' else (D,r.randrange(1,M))
            hist[max(capped(convert(wire,d,state,s,True)) for s in MENU)]+=1
        tail=1+sum(v for k,v in hist.items() if k>=max(obs))
        meta[tag]=dict(hist=hist,tail=tail,p=tail/2000)
        print(tag,meta[tag],time.perf_counter()-t,flush=True)
    meta['seconds']=time.perf_counter()-t
    save('cap.json',meta)
if __name__=='__main__':run_cap()
