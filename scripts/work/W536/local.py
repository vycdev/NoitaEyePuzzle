"""Center designation conditional on the entire similarity matrix per base."""
from family import generate,stars
from screen import OUT,seed,load,graph,profiles,matrices
from replay import physical,sparse
from robust import holm
from itertools import combinations
import time,json

def evaluate(x,holes,bases,arm,c):
    eye=arm=='local-eye'
    rng=seed(arm+'-null',c)
    mats=matrices(profiles(x,holes)[0])
    if eye:
        y,masks,g=physical()
        alt=sparse(y,masks)[1]
    obs,p,records=[],[],[]
    err=0
    for digit in bases:
        choices=[]
        for base in digit:
            size=len(base)
            table=[]
            for center in base:
                leaves=[i for i in base if i!=center]
                def contrast(m):
                    return (sum(m[center][i] for i in leaves)/(size-1)
                            -sum(m[i][j] for i,j in combinations(leaves,2))*2/((size-1)*(size-2)))
                row=list(map(contrast,mats))
                if eye:
                    for m,v in zip(alt,row):
                        total=sum(m[i][j] for i in base for j in base)
                        touch=sum(m[i][center] for i in base)
                        err=max(err,abs(v-(size*touch-total)/((size-1)*(size-2))))
                table.append(row)
            choices.append(table)
        val=[sum(t[0][d] for t in choices)/len(choices) for d in range(2)]
        null=[]
        for _ in range(999 if eye else 199):
            u,v=zip(*(rng.choice(t) for t in choices))
            null.append((sum(u)/len(u),sum(v)/len(v)))
        obs.append(val)
        p.append([(1+sum(s[d]>=val[d]-1e-13 for s in null))/(1+len(null)) for d in (0,1)])
        if eye:
            records.append(dict(bases=digit,table=choices,null=null))
    adj=holm(list(map(max,p)))
    row=dict(obs=obs,p=p,holm=adj,hit=[a<=.05 and min(v)>0 for a,v in zip(adj,obs)])
    if eye:
        assert err<1e-13
        row.update(records=records,error=err)
    return row

if __name__=='__main__':
    start=time.perf_counter()
    x,holes,values=load()
    bases=stars(graph(values))
    result={}
    for k,digit in enumerate(bases):
        for tag in ['positive','negative']:
            arm=f'local-{k+1}-{tag}'
            rows=[]
            for case in range(24):
                y,members=generate(x,holes,digit,arm,case,n=15,leaves=1)
                rows.append(dict(members=members,**evaluate(y,holes,bases,arm,case)))
            result[arm]=rows
            print(arm,sum(r['hit'][k] for r in rows),sum(any(r['hit']) for r in rows),flush=True)
    result['eye']=evaluate(x,holes,bases,'local-eye',0)
    print({k:v for k,v in result['eye'].items() if k!='records'})
    for r in result['eye']['records']:
        for d in [0,1]:
            v=[t[0][d] for t in r['table']]
            print(sum(a>1e-13 for a in v),sum(a< -1e-13 for a in v),
                  (sum(v)-max(v))/(len(v)-1),(sum(v)-min(v))/(len(v)-1))
    result['seconds']=time.perf_counter()-start
    (OUT/'local.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
