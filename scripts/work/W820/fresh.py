from prefix import *

PART=[0,0,0,1,2,3,2,2,2]


def jobs(msgs,d,settings):
    for i,rule,mode in settings:
        base,stop=PAIRS[i]
        B=d[base]
        if w.start_of(*rule)==1 and B[0]==msgs[0][1]:continue
        tr=trace(B,rule,msgs)
        data=B,rule,mode,stop,tr,msgs
        yield label((i,rule,mode)),data,solve_split(data,PART,37)


def recheck(d,msgs):
    start=cpu()
    results={}
    for key,data,case in jobs(msgs,d,MENU):
        alt,tab=deferred([case],4,300,20000000,100,prog='whole')[0]
        assert not tab
        results[key]=alt
    assert len(results)==36
    print(c.Counter(v[4] for v in results.values()),cpu()-start,flush=True)
    save('six_proof',dict(cpu=cpu()-start,results=results))


def run():
    d,msgs=decks(),eyes()
    assert cuts(msgs)['6']==PART
    recheck(d,msgs)
    prior=json.load((OUT/'prefix.json').open())['packets']
    prior.update(json.load((OUT/'prefix_more.json').open())['packets'])
    freq=c.Counter(v['results']['6']['37'][3] for k,v in prior.items() if k!='eyes')
    settings=sorted(MENU,key=lambda v:(-v[-1],-freq[label(v)]))
    start=cpu()
    g,h=rng('freshG'),rng('freshB')
    results=[]
    for j in range(128):
        p=g.sample(range(83),83)
        ix=h.sample(range(74),74)
        rows=[[r[0]]+[p[x] for x in r[1:]] for r in msgs]
        heads={k:[v[x] for x in ix]+v[74:] for k,v in d.items()}
        for z,(B,packet) in enumerate([(d,rows),(heads,msgs)]):
            hit=None
            tested=0
            for key,data,case in jobs(packet,B,settings):
                res,tab=deferred([case],16,8,50000,80)[0]
                tested+=1
                if tab is not None:
                    confirm(data,PART,tab)
                    hit=key
                    break
            results.append([z,j,tested,hit])
        if cpu()-start>14.7:break
    print(cpu()-start,c.Counter((z,k is not None) for z,j,v,k in results))
    save('fresh',dict(cpu=cpu()-start,settings=list(map(label,settings)),results=results))


if __name__=='__main__':run()
