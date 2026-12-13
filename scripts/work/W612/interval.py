"""Price each intermediate physical budget, retaining the admissible row counts."""
from trade import *
def slacks(data,cert,budget):
    keys,rows,terms,_=data
    table={(j,x,tuple(t)):v for (j,x,t),v in cert['prices']}
    v=[table[k] for k in keys]
    y=cert['y'];scale=cert['scale']
    cost=weights(list(chain(*C)))
    values=np.array([sum(cost[e] for e in combinations(r,2)) for r in rows])
    gap=np.array([sum(y[x] for x in r)-sum(v[i] for i in m) for r,m in zip(rows,terms)])-scale*values
    rem=sum(y)+budget*cert['penalty']-cert['raw']-(cert['upper']-1)*scale
    assert min(gap)>=0
    return gap,rem
if __name__=='__main__':
    t=time.monotonic()
    data=build()
    out={}
    for b in range(128,135):
        r=out[b]=prices(data,b)
        g,rem=slacks(data,r,b)
        print(b,r['upper'],rem,sum(g<=rem),flush=True)
        save('interval',out)
    print(time.monotonic()-t)
