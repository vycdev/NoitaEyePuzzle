"""Generate universal per-type inequalities. Verification in dual_check.py."""
import json
import time
from test_screen import OUT,L,eye
from rare import certify

M = 45


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def resources(wires):
    out = []
    for w in wires:
        r = certify(w)
        out.extend([r['distinct'],-len(w),-r['singletons'],-r['weight'],-r['internal']//2])
    return out


class Tableau:
    # basic = rhs - A nonbasic, objective = constant - costs nonbasic
    def __init__(self,target):
        self.base = list(range(M))
        self.free = list(range(M,2*M))
        self.rows = [[float(i==j) for j in range(M)]+[1.] for i in self.base]
        self.costs = [float(max(0,-v)) for v in target]+[sum(map(lambda v:max(0,v),target))]
        for j,v in enumerate(target):
            if v<=0:
                self.base[j],self.free[j] = self.free[j],self.base[j]
            else:
                self.costs[j] = float(v)
        self.pivots = 0

    def append(self,ineq):
        row = [float(ineq[j]) if j<M else 0. for j in self.free]+[1.]
        for k,r in zip(self.base,self.rows):
            if k<M and ineq[k]:
                v = ineq[k]
                row = [x-v*y for x,y in zip(row,r)]
        self.base.append(M+len(self.rows))
        self.rows.append(row)

    def optimize(self):
        for _ in range(5000):
            i = min(range(len(self.rows)),key=lambda i:self.rows[i][-1])
            row = self.rows[i]
            if row[-1]>=-1e-8:
                x = [0.]*M
                for j,r in zip(self.base,self.rows):
                    if j<M:
                        x[j] = max(0.,r[-1])
                return x
            _,j = min((max(0,self.costs[j])/-v,j) for j,v in enumerate(row[:-1]) if v<-1e-8)
            div = row[j]
            row[j] = 1.
            row[:] = [v/div for v in row]
            for r in self.rows+[self.costs]:
                if r is row or abs(r[j])<1e-12:
                    continue
                u = r[j]
                r[j] = 0.
                r[:] = [v-u*a for v,a in zip(r,row)]
            self.base[i],self.free[j] = self.free[j],self.base[i]
            self.pivots += 1
        raise RuntimeError('pivot cap')


def choices(cap,prices):
    # Include d=0 with positive f as a harmless relaxation.
    states = []
    for f in range(2*max(2,cap)+1):
        possible = []
        for d in range(min(f,max(2,cap))+1):
            promote = cap<2 and d==2
            row = (d,-f,-max(0,2*d-f),-max(0,4-f) if promote else 0,-int(promote and f==2))
            possible.append((dot(row,prices),row))
        states.append(max(possible))
    return states


def separate(x):
    groups = {}
    for p in range(1,128):
        caps = tuple(min(5,(p*n+3080)//3081) for n in L)
        groups.setdefault(caps,[]).append(p)
    j = min(range(1,M,5),key=lambda j:x[j])
    violated = []
    for caps,ps in groups.items():
        scores = [0.]
        history = []
        for i,b in enumerate(caps):
            vals = choices(b,x[5*i:5*i+5])
            best = [-1e20]*min(len(scores)+len(vals)-1,ps[-1]+1)
            back = [None]*len(best)
            for k,(v,r) in enumerate(vals):
                for h,y in enumerate(scores):
                    if h+k>=len(best):
                        break
                    if v+y>best[h+k]:
                        best[h+k] = v+y
                        back[h+k] = r
            scores = best
            history.append(back)
        score,t = max((v-x[j]*max(0,ps[0]-s),s) for s,v in enumerate(scores))
        if score<=1+1e-7:
            continue
        extra = max(0,ps[0]-t)
        terms = []
        for back in reversed(history):
            r = back[t]
            terms.append(r)
            t += r[1]
        assert t==0
        row = list(sum(reversed(terms),()))
        row[j] -= extra
        assert abs(dot(row,x)-score)<1e-6
        violated.append((score,row))
    return sorted(violated,reverse=True)


def main():
    before = time.perf_counter()
    target = resources(eye())
    tab = Tableau(target)
    best = 0
    trace = []
    for i in range(2000):
        x = tab.optimize()
        cuts = separate(x)
        factor = cuts[0][0] if cuts else 1
        lower = dot(x,target)/factor
        if lower>best:
            best = lower
            coeff = [int(round(v*1000000)) for v in x]
        trace.append([len(cuts),lower])
        if i%20==0 or not cuts:
            print(i,tab.pivots,len(cuts),best,flush=True)
        if not cuts:
            break
        for _,row in cuts[:6]:
            tab.append(row)
    result = dict(coeff=coeff,target=target,trace=trace,pivots=tab.pivots,seconds=time.perf_counter()-before)
    (OUT/'dual.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
