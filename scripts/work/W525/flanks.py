"""Finite source laws and bounds for ordered sign flanks. No Eye input."""
from screen525 import *
import subprocess, itertools, decimal
from collections import defaultdict
from fractions import Fraction as F
import certificate as cert
cert.GRID=256
GRID=cert.GRID
TMP=Path('generated/work_W525')

def signature(row,mask):
    # A block of b adjacent hits has b-1 pairs of facing S flanks.
    out=[]
    for l,h in mask:
        i=row.find('*',l,h)
        while i!=-1:
            j=i+1
            while j<h and row[j]=='*':j+=1
            out.append((l,h,j-i,row[i-1] if i>l else '_',row[j] if j<h else '_'))
            i=row.find('*',j,h)
    return tuple(out)

class Runner:
    def __init__(self):
        self.p=subprocess.Popen([TMP/'overwrite'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    def count(self,rows,keys):
        n=len(rows[0])
        lines=[f'{n} {len(rows)} {len(keys)}']
        for key in keys:
            lines.append(str(len(key))+' '+' '.join(' '.join(map(str,z)) for z in key))
        lines+=rows
        self.p.stdin.write('\n'.join(lines)+'\n')
        self.p.stdin.flush()
        out=list(map(int,self.p.stdout.readline().split()))
        assert len(out)==len(keys)
        return out
    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0

def check(runner):
    seen=0
    for n in range(1,11):
        rows=[''.join(x) for x in itertools.product('CV',repeat=n)]
        for mask in [[(0,n)],[(0,n//2),(n//2+1,n)]]:
            mask=[(a,b) for a,b in mask if a<b]
            for t in range(n+1):
                exact=Counter()
                for sites in itertools.combinations(range(n),t):
                    for row in rows:
                        v=list(row)
                        for i in sites:v[i]='*'
                        exact[signature(''.join(v),mask)]+=1
                        seen+=1
                ans=runner.count(rows,exact)
                for key,x in zip(exact,ans):
                    q=math.comb(n-sum(b-a for a,b in mask),t-sum(z[2] for z in key))
                    assert x*q==exact[key],(key,x,q,exact[key])
    return seen

def streams(b,vowel):
    out={}
    for arm,(text,pos) in b.streams.items():
        out[arm]=(''.join('*' if x.isdigit() else 'V' if vowel and x in 'AEIOUYÄÖ' else 'C' for x in text),pos)
    return out

def panel(st,n,mask,runner):
    rows=defaultdict(list)
    counts={}
    for arm in 'WD':
        text,pos=st[arm]
        counts[arm]=defaultdict(Counter)
        for i,j in enumerate(pos):
            row=text[j:j+n]
            t=row.count('*')
            counts[arm][t][signature(row,mask)]+=1
            if arm=='W':
                s0,p0=st['R']
                rows[t].append(s0[p0[i]:p0[i]+n])
    w,d=counts.values()
    tabs={'R':[],'D':[]}
    overlap=0
    for t,keys in w.items():
        nw=len(rows[t])
        nd=sum(d[t].values())
        overlap+=min(nw,nd)
        assert math.comb(n,t)*nw<2**64
        hits=runner.count(rows[t],keys)
        qr=0
        for key,x in zip(keys,hits):
            p=keys[key]
            y=math.comb(n-sum(h-l for l,h in mask),t-sum(k[2] for k in key))
            qr+=x*y
            tabs['R'].append((t,key,p,F(x*y,p*math.comb(n,t))))
            if nd:
                tabs['D'].append((t,key,F(p*min(nw,nd),nw),F(d[t][key]*nw,p*nd)))
        assert qr<=math.comb(n,t)*nw
    assert sum(x[2] for x in tabs['R'])==len(st['W'][1])
    assert sum(x[2] for x in tabs['D'])==overlap
    return tabs

def hist(tab):
    # Integer W mass units. Missing Q support has ratio zero.
    common=math.lcm(*(x[2].denominator for x in tab))
    poly=Counter()
    for _,_,p,q in tab:
        if q:
            j=cert.floor_bin(q.numerator,q.denominator)
            poly[j]+=int(p*common)
    total=int(sum(x[2] for x in tab)*common)
    assert sum(poly.values())<=total and sum(x[2]*x[3] for x in tab)<=F(total,common)
    return total,poly

def bound(poly,total,roots,side,terms=9):
    free=total-sum(poly.values())
    got=free
    cost=0
    for j in sorted(poly):
        u,v=divmod(j+side*terms,GRID)
        ratio=roots[v]+side
        if u>=0:ratio<<=u
        else:ratio=(ratio+side*((1<<(-u))-1))>>(-u)
        if 32*(cost+poly[j]*ratio)>3*total*cert.DEN:
            frac=F(3*total*cert.DEN-32*cost,32*poly[j]*ratio)
            sens=F(got,total)+frac*F(poly[j],total)
            return dict(value=float(sens),below=sens<F(3,4),threshold=j,fraction=float(frac),
                        num=str(sens.numerator),den=str(sens.denominator))
        got+=poly[j]
        cost+=poly[j]*ratio
    return dict(value=1.,below=False,threshold=None)

def power(tabs,roots):
    terms=[hist(tab) for tab in tabs]
    total=math.prod(x[0] for x in terms)
    poly=cert.merge([x[1] for x in terms])
    return dict(upper=bound(poly,total,roots,0),lower=bound(poly,total,roots,1),
                singular=1-sum(poly.values())/total,states=len(poly),
                support=[len(t) for t in tabs])

def tiny(roots):
    # Two distinct panel multiset laws repeated over nine panels.
    tabs=[[(0,(),1,F(0)),(1,(),2,F(2,3)),(2,(),4,F(7,6))],
          [(1,(),2,F(2,5)),(2,(),1,F(11,5))]]*4+[[ (0,(),1,F(1)) ]]
    prices=Counter()
    for path in itertools.product(*tabs):
        prices[math.prod(x[3] for x in path)]+=math.prod(x[2] for x in path)
    den=sum(prices.values())
    cash=F(3*den,32)
    got=0
    for q,p in sorted(prices.items()):
        v=p if not q else min(p,cash/q)
        cash-=q*v
        got+=v
    result=power(tabs,roots)
    assert result['lower']['value']<=got/den<=result['upper']['value']
    return float(got/den)

def main():
    start=time.perf_counter()
    if hasattr(sys,'set_int_max_str_digits'):sys.set_int_max_str_digits(0)
    runner=Runner()
    roots=cert.table()
    res={'tiny':tiny(roots),'checks':check(runner)}
    print(res,flush=True)
    b=s.Book('FI')
    st=streams(b,True)
    text,pos=st['W']
    top=sum(max(text[j:j+n].count('*') for j in pos) for n in s.L)
    assert all(b.dp[0].get(i) for i in range(top+1))
    res['maxW']=top
    for label,mask in [('A',s.MASK),('full',[[(0,n)] for n in s.L])]:
        for vowel in (True,False):
            name=label+('V' if vowel else 'C')
            st=streams(b,vowel)
            rows=[panel(st,n,m,runner) for n,m in zip(s.L,mask)]
            if name=='AV':
                # For independent sampling, save finite log bins on W support.
                store=[]
                for tab in rows:
                    store.append({a:[[t,k,cert.floor_bin(q.numerator,q.denominator) if q else None]
                                         for t,k,p,q in v] for a,v in tab.items()})
                (TMP/'bins.json').write_text(json.dumps(store))
            res[name]={}
            for a in 'RD':
                vals=power([x[a] for x in rows],roots)
                res[name][a]=vals
                print(name,a,vals['lower']['value'],vals['upper']['value'],vals['singular'],flush=True)
    runner.close()
    res['seconds']=time.perf_counter()-start
    (OUT/'oracle.json').write_text(json.dumps(res)+'\n')
if __name__=='__main__':main()
