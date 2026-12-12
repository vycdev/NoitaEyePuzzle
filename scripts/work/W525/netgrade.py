"""Score fresh networks; labels are never classifier inputs here."""
from evaluate import *
from statistics import mean

def report(rows,step,thresholds,p):
    groups=[rows[j::step] for j in range(step)]
    pairs=[[(x[0]-x[1],x[0]-x[2]) for x in group] for group in groups]
    def margin(a,b):return min(a-thresholds[0],b-thresholds[1])
    calls=[sum(margin(*w)>0 for w in g) for g in pairs]
    assert calls==[sum(x[0]-x[1]>thresholds[0] and x[0]-x[2]>thresholds[1] for x in g)
                   for g in groups]
    areas=[auc([w[j] for w in pairs[0]],[w[j] for w in pairs[j+1]]) for j in range(2)]
    rank=hit=total=0
    for i,x in enumerate(groups[0]):
        ids=set(sorted(range(83),key=lambda j:-x[3+j])[:7])
        chart=p.read(83)
        row=p.read(1027)
        target={j for j,t in enumerate(chart) if t==28}
        assert len(target)==7
        rank+=len(ids&target)
        q=0
        for n,idx in zip(s.L,s.FREE):
            for j in idx:
                y=row[q+j]
                hit+=y in target and y in ids
                total+=y in target
            q+=n
        p.seek((step-1)*1110,1)
    return dict(calls=calls,auc=areas,margins=[mean(margin(*w) for w in g) for g in pairs],
                overlap=rank/len(groups[0]),hits=hit,total=total,recall=hit/total)

def run(lang):
    st=time.perf_counter()
    res={}
    with (TMP/(lang+'Logit.txt')).open() as f:
        for mode in ('degree','hidden','marked'):
            def read(n):
                vals=[list(map(float,next(f).split())) for _ in range(n)]
                assert all(len(x)==86 and all(map(math.isfinite,x)) for x in vals)
                return vals
            cal=read(3072)
            cuts=[sorted(x[0]-x[j] for x in cal[j::3])[927] for j in (1,2)]
            out={'threshold':cuts}
            with (TMP/(lang+'Net.bin')).open('rb') as p:
                for law,k in [('original',5),('common',4)]:
                    out[law]=report(read(2048*k),k,cuts,p)
                    print(lang,mode,law,out[law],flush=True)
                assert p.read()==b''
            res[mode]=out
        assert f.read()==''
    res['seconds']=time.perf_counter()-st
    (OUT/('net'+lang+'.json')).write_text(json.dumps(res)+'\n')

if __name__=='__main__':run(sys.argv[1])
