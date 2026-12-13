"""Cross-check secondary tests with direct base-five comparison and cut sets."""
from screen import *
from functools import lru_cache

@lru_cache(None)
def cutset(a,b):
    return set(range(min(a,b),max(a,b)))

def read(packet,arm):
    result=den=0
    for row,ids in zip(packet,free):
        allowed=set(ids)
        prev=0
        for j in range(1,len(row)-1):
            if {j-1,j,j+1}<=allowed and row[j-1]!=row[j+1]:
                a,b,c=row[j-1:j+2]
                den+=1
                if arm=='cuts':
                    result+=len(cutset(a,b)&cutset(b,c))
                elif sorted([digits[a],digits[b],digits[c]])[1]!=digits[b]:
                    prev+=1
                    result+=max(prev-2,0)
                    continue
            prev=0
    return Fraction(result,den if arm=='cuts' else 1)

def case(arm,tag,x,saved,n):
    obs=read(x,arm)
    assert obs==(saved['score'] if arm=='long' else Fraction(*saved['total']))
    for label in ('N','R'):
        ge=0
        for i in range(n):
            g=rng('-'.join([arm,tag,label]),i)
            if label=='N':
                y=shuffle(g)
            else:
                r=order(g)
                y=[[r[v] for v in z] for z in x]
            ge+=read(y,arm)>=obs
        assert ge==saved[label]['ge']
        assert saved[label]['p']==(ge+1)/(n+1)

if __name__=='__main__':
    start=time.monotonic()
    report={}
    for arm in ['long','cuts']:
        d=json.loads((OUT/(arm+'.json')).read_text())
        for base in ['neg','pos']:
            for i,ref in enumerate(d[base]):
                x=shuffle(rng(arm+'-'+base,i))
                if base=='pos':
                    plant(x)
                case(arm,base+str(i),x,ref,199)
        case(arm,'eye',eye,d['eye'],999)
        report[arm]=48*398+1998
        print(arm,'matched',flush=True)
    report['seconds']=time.monotonic()-start
    (OUT/'replay_extra.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
