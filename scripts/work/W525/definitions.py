"""Adjacency-matrix versus consecutive readings on identical primary N draws."""
from screen525 import *
import verify

def metrics(p,runs):
    direct=[0]*83
    inverse=[0]*83
    back=[0]*83
    for v,row in zip(p,runs):
        for l,h in row:
            for j in range(l+1,h):
                a,b=v[j-1],v[j]
                direct[a]|=1<<b
                inverse[b]|=1<<a
                if j+1<h and v[j+1]==a:back[b]|=1<<a
    diag=[a&b for a,b in zip(direct,inverse)]
    return (sum(bin(x).count('1') for x in diag),sum(bool(x) for x in diag),
            sum(bool(x) for x in back),sum(bin(x).count('1') for x in back))

def run():
    t=time.perf_counter()
    free,runs=verify.geometry()
    d=json.loads((OUT/'primary.json').read_text())
    res={}
    with (Path('generated/work_W525')/'primary.bin').open('rb') as f:
        for lang in s.BOOK:
            data=[[],[],[]]
            for i,trip in enumerate(d[lang]['data']):
                f.read(83)
                for j,a in enumerate(trip):
                    p=[f.read(n) for n in s.L]
                    p=list(map(list,p))
                    r=verify.random_stream(lang+s.ARMS[j],i)
                    raw=metrics(p,runs)
                    cols=list(zip(*(metrics(verify.replay(p,free,r)[0],runs) for _ in range(99))))
                    assert raw[0]==2*a['raw'][1] and raw[3]==a['raw'][2]
                    for k,u,scale in [(0,1,2),(3,2,1)]:
                        assert sum(cols[k])==scale*a['s'][u]
                        assert sum(x*x for x in cols[k])==scale**2*a['ss'][u]
                    row=[]
                    for k in range(3):
                        col=cols[k]
                        m=sum(col)
                        w=99*sum(x*x for x in col)-m*m
                        row.append((99*raw[k]-m)/math.sqrt(w) if w else None)
                    assert row[0]==a['z'][1]
                    data[j].append(row)
            result={}
            for k,name in enumerate(['trace','vertices','centers']):
                vectors=[]
                for j in range(3):
                    a=[]
                    for i,row in enumerate(data[j]):
                        x=d[lang]['data'][i][j]['z'].copy()
                        x[2]=row[k]
                        a.append(x)
                    vectors.append(a)
                m=fit([row[:64] for row in vectors])
                ids=[[i for i in range(64,96) if score(v[i],m)[1]] for v in vectors]
                result[name]=dict(calls=list(map(len,ids)),ids=ids,missing=sum(x[2]==None for a in vectors for x in a))
            res[lang]=result
            print(lang,{k:v['calls'] for k,v in result.items()},flush=True)
        assert not f.read()
    res['seconds']=time.perf_counter()-t
    (OUT/'definitions.json').write_text(json.dumps(res)+'\n')

if __name__=='__main__':run()
