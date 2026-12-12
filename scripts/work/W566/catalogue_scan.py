"""Audit the local scan under ascertainment of the same atlas."""
import sys
from main import rng, save, OUT, json, time, eyes, legal, replay
from selective import Select, cuts, detect, EXPECTED, Fixed
from transfer import setup

def controls(low,i):
    r=rng('catalogue-block',i)
    candidates=[]
    for j,w in enumerate(low.ws):
        p=Fixed(w,j,True)
        if sum(p.mark[w[x]] for x in p.move)>=8:
            candidates.extend((j,x) for x in p.move if all(t in p.move for t in range(x,x+8)))
    assert {j for j,x in candidates}=={0,3,4,5}
    for _ in range(100000):
        j,x=r.choice(candidates)
        pos=low.draw(r)
        p=Fixed(pos[j],j,True)
        marks=[pos[j][t] for t in p.move if p.mark[pos[j][t]]]
        if len(marks)<8: continue
        others=[pos[j][t] for t in p.move if not p.mark[pos[j][t]]]
        rest=[t for t in p.move if t not in range(x,x+8)]
        for trial in range(100000):
            w=bytearray(pos[j])
            r.shuffle(marks)
            w[x:x+8]=bytes(marks[:8])
            pool=others+marks[8:]
            r.shuffle(pool)
            for t,y in zip(rest,pool): w[t]=y
            if not legal(w): continue
            b=pos[:]
            b[j]=bytes(w)
            if cuts(b)!=low.cut or detect(b)!=EXPECTED: continue
            p.check(b[j])
            assert all(p.mark[z] for z in w[x:x+8])
            return b,low.draw(r),[j,x],len(candidates),trial+1
        raise RuntimeError('block cap')
    raise RuntimeError('positive cap')

def check(sampler,scans,ws,tag,arm,i,n):
    r=rng('catalogue-'+tag+'-'+arm,i)
    ys=[scan.evaluate(w,True) for scan,w in zip(scans,ws)]
    best=min(v[1] for v in ys)
    obs=[v[0] for v in ys]
    assert all(p.check(w)==s for p,w,s in zip(sampler.pan,ws,obs))
    sampler.stats.clear()
    local=total=spot=0
    sums=[0]*9
    for z in range(n):
        b=sampler.draw(r)
        vals=[s.evaluate(w,z%100==0) for s,w in zip(scans,b)]
        local+=int(min(v[1][0] for v in vals)<=best[0])
        total+=int(sum(v[0] for v in vals)>=sum(obs))
        spot+=int(sum(vals[2][2][24:28])==4)
        for j,v in enumerate(vals): sums[j]+=v[0]
    return dict(p=(local+1)/(n+1),pooled=(total+1)/(n+1),best=best,obs=obs,spot=spot,
                breadth=sum(n*v>x for v,x in zip(obs,sums)),proposals=dict(sampler.stats))

def run(arm):
    start=time.perf_counter()
    ws=eyes()
    scans,scores=setup(arm)
    low=Select(ws,True)
    sampler=low if arm=='low' else Select(ws,False)
    records=[]
    for i in range(24):
        pos,neg,loc,starts,trials=controls(low,i)
        record=dict(loc=loc,starts=starts,trials=trials)
        for tag,wires in [('pos',pos),('neg',neg)]:
            record[tag]=check(sampler,scans,wires,tag,arm,i,199)
        records.append(record)
        print(arm,i,time.perf_counter()-start,flush=True)
    observed=check(sampler,scans,ws,'eye',arm,0,999)
    assert [str(scores[observed['best'][0]]),*observed['best'][1:]]==json.loads((OUT/'local.json').read_text())['best']
    save('catalogue_'+arm,dict(records=records,eye=observed,seconds=time.perf_counter()-start))

def summary():
    data=[json.loads((OUT/('catalogue_'+a+'.json')).read_text()) for a in ('N','low')]
    for tag in ('pos','neg'):
        calls=pooled=contains=right=0
        for a,b in zip(*(d['records'] for d in data)):
            assert a['loc']==b['loc'] and a[tag]['obs']==b[tag]['obs'] and a[tag]['best']==b[tag]['best']
            called=max(a[tag]['p'],b[tag]['p'])<=.0125
            calls+=called
            u,v=sorted([a[tag]['pooled'],b[tag]['pooled']])
            pooled+=int(u<=.025 and v<=.05 and a[tag]['breadth']>=5)
            if called and tag=='pos':
                j,start=a['loc']
                _,idx,w,x,_=a[tag]['best']
                right+=int(idx==j)
                contains+=int(idx==j and x<=start and x+w>=start+8)
        print(tag,calls,pooled,right,contains)
    for d in data:
        print(d['seconds'],d['eye'],d['records'][0]['starts'],
              d['eye']['spot']+sum(rec[t]['spot'] for rec in d['records'] for t in ['pos','neg']))

if __name__=='__main__':
    if sys.argv[1]=='summary': summary()
    else: run(sys.argv[1])
