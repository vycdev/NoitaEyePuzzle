"""Preserve suffix seams and atlas on eligible E only."""
from challenge import m,seed,lib,I,U,c,BARS
from verify import read
import time


def eligible():
    for lang in BARS:
        rows = read('test'+lang)
        a,d,v = [sum(t[k]['full']['S']>BARS[lang]['full'] for t in rows) for k in 'ADV']
        assert a<=3 and d<=3 and v>=24


def run():
    eligible()
    start = time.perf_counter()
    rows = m.eye()
    ranks = {x:i for i,x in enumerate(sorted(set(sum(rows,[]))))}
    raw = bytes(ranks[x] for line in rows for x in line)
    B = 19999
    lib.conditional.argtypes = [U,c.c_char_p,c.c_char_p,I,I,c.POINTER(I)]
    report = {}
    ps = {}
    for mode in ['regular','prefix','atlas']:
        locked = bytes(int(j<(1 if mode=='regular' else 24) or mode=='atlas' and x)
                       for mask in m.MASK for j,x in enumerate(mask))
        out = (I*((B+1)*90))()
        peak = lib.conditional(seed('copy'+mode,0),raw,locked,int(mode=='atlas'),B,out)
        assert peak>0
        means = [sum(out[j+90::90])/B for j in range(90)]
        def summarize(seq,z=0):
            return [sum(seq[x+z::10]) for x in range(5)]
        def weighted(seq):
            return sum(w*x for w,x in zip(m.W,seq))
        observed = summarize(out[:90])
        original = read('eye')['masked' if mode=='atlas' else 'full']['obs']
        assert observed==[x+y for x,y in zip(original,original[5:])]
        panels = [weighted([means[j]-out[j] for j in range(p,p+5)]) for p in range(0,90,10)]
        vals = [summarize(out[j:j+90]) for j in range(0,len(out),90)]
        ranks = [sum(weighted(x)-5*x[0]*drop<=weighted(observed)-5*observed[0]*drop for x in vals)
                 for drop in (0,1)]
        for i,k in enumerate(ranks):
            ps[mode+str(i)] = k/(B+1)
        result = dict(peak=peak,free=len(raw)-sum(locked),obs=observed,mean=summarize(means),
                      pairs=summarize(out[:90],5),pairMean=summarize(means,5),
                      S=sum(panels),tailS=sum(panels)-5*(summarize(means)[0]-observed[0]),
                      ranks=ranks,panels=panels,loo=[sum(panels)-v for v in panels],
                      splits=[[sum(panels[:i]),sum(panels[i:])] for i in [4,5]]+
                             [[sum(panels[::2]),sum(panels[1::2])]])
        report[mode]=result
        print(mode,result,flush=True)
    holm = {}
    for i,k in enumerate(sorted(ps,key=ps.get)):
        holm[k] = min(1,max([ps[k]*(6-i)]+list(holm.values())))
    report['holm']=holm
    m.save('transfer',report)
    print(holm,time.perf_counter()-start)


if __name__=='__main__':
    run()
