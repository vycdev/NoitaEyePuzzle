from structure import relation,partitions,z3,combinations,monotonic,OUT,books,eyes,code,tokens,json
import sys


class Guarded:
    def __init__(self,t,kind):
        n=len(t)
        x=z3.Consts(' '.join(f'l{i}' for i in range(n+1)),z3.DeclareSort('Symbol'))
        self.drop=z3.Bools(' '.join(f'd{i}' for i in range(n)))
        self.s=z3.Solver()
        self.s.set(timeout=30000)
        def pair(i,j):
            a=z3.And(x[i]==x[j],x[i+1]==x[j+1])
            if kind[0]=='O':
                return a
            return z3.Or(a,z3.And(x[i]==x[j+1],x[i+1]==x[j]))
        flag=[z3.BoolVal(False)]
        for i in range(1,n):
            flag.append(z3.And(pair(i-1,i),z3.Not(flag[-1])) if kind[1]=='C' else flag[0])
        for i,j in combinations(range(n),2):
            equal=z3.And(pair(i,j),flag[i]==flag[j])
            self.s.add(z3.Or(self.drop[i],self.drop[j],equal if t[i]==t[j] else z3.Not(equal)))

    def check(self,d):
        return str(self.s.check(z3.AtMost(*self.drop,d)))


def validate(kind):
    allowed=set()
    for x in partitions(5):
        tokens_x=tokens(''.join(map(str,x)),'XXX'+kind)
        for i in range(4):
            allowed.add((i,tuple(code(tokens_x[:i]+tokens_x[i+1:]))))
    for t in partitions(4):
        ok=any((i,tuple(code(t[:i]+t[i+1:]))) in allowed for i in range(4))
        assert Guarded(t,kind).check(1)==relation(t,kind,budget=1)==('sat' if ok else 'unsat')
    s=''.join(books()['FI'][0])[:98]
    t=code(tokens(s,'XXX'+kind))
    j=next(j for j,x in enumerate(t) if x in t[:j])
    t[j]=max(t)+1
    assert Guarded(t,kind).check(1)==relation(t,kind,budget=1)=='sat'


if __name__=='__main__':
    start=monotonic()
    report={}
    for kind in sys.argv[1:]:
        validate(kind)
        rows=[]
        for i,t in enumerate(eyes()):
            g=Guarded(t,kind)
            row=[]
            for d in (1,2,3):
                a=g.check(d)
                b=relation(t,kind,budget=d)
                assert a==b or 'unknown' in (a,b)
                row.append([a,b])
                if a!='unsat' or b!='unsat':
                    break
            print(kind,i,row,round(monotonic()-start,2),flush=True)
            rows.append(row)
            report[kind]=rows
            report['seconds']=monotonic()-start
            (OUT/('errors_'+kind[0]+'.json')).write_text(json.dumps(report)+'\n')
