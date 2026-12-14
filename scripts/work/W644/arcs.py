from test import physical, menu, load_books, OUT, BULK, LENGTHS
from itertools import combinations
import hashlib, json, random, subprocess
from fractions import Fraction

groups=[tuple(range(9))]+list(combinations(range(9),3))
def packet(rows):
    return ''.join(' '.join(map(str,[len(p),*p]))+'\n' for p in rows)

def controls():
    rng=random.Random(int(hashlib.sha256(b'W644|arcs|1').hexdigest(),16))
    books=list(load_books().values())
    inputs=[]
    expected=[]
    for tiny in (True,False):
        for j,(name,(u,v,s,h)) in enumerate(menu()):
            initial=[rng.randrange(83) for _ in range(12)]
            mask=[rng.randrange(83) for _ in range(136)]
            plain=[]
            wire=[]
            for k,n in enumerate(LENGTHS):
                if tiny:
                    p=[rng.randrange(83) for _ in range(rng.randrange(1,9))]
                else:
                    p=[82 if (i+k)%17==0 else z for i,z in enumerate(books[(k+j)%2][k+1][:n])]
                plain.append(p)
                history=initial.copy()
                y=[]
                for t,z in enumerate(p):
                    y.append((z+mask[t]+history[-1-u[t%5]]+s*history[-1-v[t%5]])%83)
                    history.append(y[-1] if h=='y' else z)
                wire.append(y)
            inputs.append(' '.join(map(str,[int(h=='x'),s,*u,*v]))+'\n'+packet(wire))
            def bound(group):
                if not tiny:return sum(z>=30 for i in group for z in plain[i])
                cost=0
                for t in range(max(len(plain[i]) for i in group)):
                    vals=[plain[i][t] for i in group if t<len(plain[i])]
                    cost+=min(sum((v-a)%83>=30 for v in vals) for a in range(83))
                return cost
            expected.append((tiny,list(map(bound,groups))))
    result=subprocess.check_output([BULK/'arcs','test'],text=True,
                                   input=str(len(inputs))+'\n'+''.join(inputs))
    assert len(result.splitlines())==len(expected)
    for (tiny,ref),line in zip(expected,result.splitlines()):
        values=list(map(int,line.split()))
        assert len(values)==85
        assert values==ref if tiny else all(x<=z for x,z in zip(values,ref))
    return len(inputs)

def main():
    ctrl=controls()
    print(ctrl,flush=True)
    data=packet(physical()[0])
    run=subprocess.run([BULK/'arcs'],input=data,text=True,capture_output=True,check=True)
    rows=[list(map(int,l.split())) for l in run.stdout.splitlines()]
    assert len(rows)==24 and all(len(r)==7 and r[0]==22143 for r in rows)
    def summary(rs):
        return dict(total=sum(r[0] for r in rs),pooled=min(r[1] for r in rs),
                    triple=str(min(Fraction(r[2],r[3]) for r in rs)),
                    pooled_pass=sum(r[4] for r in rs),any_three=sum(r[5] for r in rs),
                    triples=sum(r[6] for r in rs))
    result=dict(controls=ctrl,runtime=run.stderr.strip(),rows=rows,
                C=[summary([r]) for r in rows[:2]],all=[summary(rows[k::2]) for k in range(2)])
    (OUT/'arcs.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['runtime'],result['C'],result['all'])
if __name__=='__main__':main()
