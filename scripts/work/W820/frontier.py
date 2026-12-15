"""Resolve lower edges of the modulus search. Save counts, never covers."""
from defer import *

CHEAP=[('defer',18,9,100000,100),('joint',18,12,300000,50)]
DEEP=[('joint',24,18,5000000,400),('whole',4,300,8000000,48)]
FINAL=[('whole',rows,500,5000000,40) for rows in (4,1,2,6)]


def run(pid,d,msgs,options,prior,seconds):
    start=cpu()
    raw=json.load((OUT/'moduli.json').open())['packets'][pid]
    old=prior.get('results',{})
    res={}
    lookup={label(s):s for s in MENU}
    @lru_cache(None)
    def data(key):
        i,rule,mode=lookup[key]
        base,stop=PAIRS[i]
        B=d[base]
        tr=trace(B,rule,msgs)
        return B,rule,mode,stop,tr,events(tr,stop)
    ranges=[]
    # Interleave alphabet sizes so caps leave a bound for each.
    queue=[[(q+1,raw['names'][i]) for q,row in enumerate(raw['eligible']) for i in row[j]]
           for j in range(3)]
    hi=[84]*3
    lo=[84]*3
    first=[next((q for q,key in line),84) for line in queue]
    for tasks in it.zip_longest(*queue):
        for j,item in enumerate(tasks):
            if item is None:continue
            q,key=item
            A=c.WIDTHS[j]
            if q>=hi[j]:continue
            ident=f'{A}/{q}/{key}'
            if ident in old:
                status=old[ident][-1][1][4]
            else:status=-1
            if status==-1:
                if cpu()-start>=seconds:
                    lo[j]=min(lo[j],q)
                    continue
                B,rule,mode,stop,tr,ev=data(key)
                case=(N,P,mode,q,83-A,ev)
                for prog,*params in options:
                    value,tab=deferred([case],*params,prog=prog)[0]
                    if tab is not None:replay_table(B,rule,mode,stop,tr,msgs,tab)
                    res.setdefault(ident,[]).append([prog,value])
                    status=value[4]
                    if status!=-1 or cpu()-start>=seconds:break
            if status==1:hi[j]=q
            if status!=0:lo[j]=min(lo[j],q)
    ranges=list(zip(first,lo,hi))
    print(pid,round(cpu()-start,3),ranges,len(res),c.Counter(v[-1][1][4] for v in res.values()),flush=True)
    allrows=dict(old)
    for k,v in res.items():allrows[k]=allrows.get(k,[])+v
    return dict(cpu=cpu()-start,ranges=ranges,results=allrows)


def launch():
    level=int(sys.argv[1])
    output={}
    if level:
        previous=json.load((OUT/f'edge{level-1}.json').open())['packets']
    else:previous={}
    for pid,d,msgs in packets():
        if level>=2 and pid=='eyes':continue
        options=(CHEAP,DEEP,FINAL)[level]
        cap=(60,300,450)[level] if pid=='eyes' else (2.5,2.0,4.0)[level]
        output[pid]=run(pid,d,msgs,options,previous.get(pid,{}),cap)
        save(f'edge{level}',dict(options=options,packets=output))


if __name__=='__main__':launch()
